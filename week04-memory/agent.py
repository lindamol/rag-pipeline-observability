"""
Memory-augmented agent.
Extends the Lab 3 ReAct pattern with recall and remember tools.
"""

import os
import sys

sys.path.append("../week03-tools")  # reuse Lab 3 tools if needed

from anthropic import Anthropic
from dotenv import load_dotenv

from memory_tool import (
    recall_memory,
    remember_fact,
    RECALL_TOOL,
    REMEMBER_TOOL,
)

from summarizer import maybe_summarize
from user_facts import inject_facts_into_system, save_fact

load_dotenv()

client = Anthropic()

SYSTEM = """You are a knowledgeable research assistant with access to a memory system
and a set of tools.

When a user asks about a topic:
1. Search your memory first with recall_memory to see what you know.
2. Answer based on retrieved context and your general knowledge.
3. If the user shares something worth remembering, use remember_fact.

Be specific and cite the sources you retrieve from memory.
Admit when you do not know something rather than speculating."""


def remember_fact_and_persist(fact: str, fact_id: str, tags: str = "") -> str:
    """
    Save fact to Chroma memory and also persist it in user_facts.json.
    """
    result = remember_fact(fact, fact_id, tags)
    save_fact(fact_id, fact)
    return result


TOOL_MAP = {
    "recall_memory": recall_memory,
    "remember_fact": remember_fact_and_persist,
}

ALL_TOOLS = [RECALL_TOOL, REMEMBER_TOOL]


def run_agent(
    user_message: str,
    history: list[dict] | None = None,
    verbose: bool = False,
    max_iters: int = 10,
) -> dict:
    """
    Run one turn of the memory-augmented agent.

    history: list of prior {role, content} messages for multi-turn use.
    Returns: {response: str, history: list, tool_calls: list}
    """
    messages = list(history or [])
    messages.append({"role": "user", "content": user_message})

    if verbose:
        print(f"\n[USER] {user_message}\n")

    tool_calls = []

    for _ in range(max_iters):
        messages = maybe_summarize(
            messages,
            threshold_tokens=3000,
            keep_recent=4,
        )

        effective_system = inject_facts_into_system(SYSTEM)

        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            system=effective_system,
            tools=ALL_TOOLS,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if verbose:
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    print(f"[THOUGHT] {block.text[:300]}")

        if response.stop_reason == "end_turn":
            final = " ".join(
                b.text for b in response.content if hasattr(b, "text")
            ).strip()

            return {
                "response": final,
                "history": messages,
                "tool_calls": tool_calls,
            }

        tool_results = []

        for block in response.content:
            if block.type == "tool_use":
                if verbose:
                    args = ", ".join(f"{k}={v!r}" for k, v in block.input.items())
                    print(f"[ACTION] {block.name}({args})")

                fn = TOOL_MAP.get(block.name)

                if fn:
                    try:
                        result = fn(**block.input)
                        is_error = False
                    except Exception as e:
                        result = f"{type(e).__name__}: {e}"
                        is_error = True
                else:
                    result = f"Unknown tool: {block.name}"
                    is_error = True

                if verbose:
                    truncated = str(result)[:300]
                    marker = "[OBS-ERR]" if is_error else "[OBSERV]"
                    print(f"{marker} {truncated}\n")

                tool_calls.append(
                    {
                        "name": block.name,
                        "input": block.input,
                        "result": result,
                        "is_error": is_error,
                    }
                )

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                        "is_error": is_error,
                    }
                )

        if tool_results:
            messages.append({"role": "user", "content": tool_results})

    return {
        "response": "(max_iters reached)",
        "history": messages,
        "tool_calls": tool_calls,
    }


if __name__ == "__main__":
    result = run_agent(
        "What do you know about me?",
        verbose=True,
    )

    print(f"\n[FINAL] {result['response']}")