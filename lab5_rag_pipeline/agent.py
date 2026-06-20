"""
RAG-augmented agent using search_knowledge_base as its primary tool.
"""

from anthropic import Anthropic
from dotenv import load_dotenv
from rag_tool import search_knowledge_base, SEARCH_TOOL

# Load ANTHROPIC_API_KEY from .env
load_dotenv()

client = Anthropic()

SYSTEM = """You are a precise research assistant with access to a knowledge base
of AI research documents. Follow these rules strictly:

1. ALWAYS call search_knowledge_base before answering any domain question.
2. Base your answer ONLY on the retrieved context. Do not add information from outside the retrieved passages.
3. After each claim, add a citation like [Context 1] or [Context 2] referring to the numbered results returned by the search tool.
4. If the knowledge base does not contain enough information, say so explicitly rather than guessing.
5. When the user's question can be answered more accurately by a targeted search, call the tool again with a refined query.
"""


def run_agent(query: str, verbose: bool = True) -> dict:
    """
    Run the RAG agent for a user query.
    The agent can call search_knowledge_base before answering.
    """

    messages = [{"role": "user", "content": query}]
    tool_calls = []

    if verbose:
        print(f"[USER] {query}\n")

    for _ in range(8):
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            system=SYSTEM,
            tools=[SEARCH_TOOL],
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if verbose:
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    print(f"[THOUGHT] {block.text[:300]}")

        if response.stop_reason == "end_turn":
            answer = " ".join(
                block.text for block in response.content if hasattr(block, "text")
            ).strip()

            return {
                "answer": answer,
                "tool_calls": tool_calls,
            }

        tool_results = []

        for block in response.content:
            if block.type == "tool_use":
                if verbose:
                    print(
                        f"[ACTION] {block.name}"
                        f"(query={block.input.get('query', '')!r})"
                    )

                result = search_knowledge_base(**block.input)

                if verbose:
                    print(f"[OBSERVATION]\n{result[:500]}\n")

                tool_calls.append(
                    {
                        "name": block.name,
                        "input": block.input,
                    }
                )

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

        messages.append({"role": "user", "content": tool_results})

    return {
        "answer": "(max iterations reached)",
        "tool_calls": tool_calls,
    }


if __name__ == "__main__":
    result = run_agent(
        "What is multi-head attention and why does it use multiple heads?"
    )

    print("\n[FINAL ANSWER]")
    print(result["answer"])

    print("\n[TOOL CALLS]")
    print(result["tool_calls"])