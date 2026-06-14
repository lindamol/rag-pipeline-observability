"""
The ReAct agent: Thought, Action, Observation, repeated.
"""

from anthropic import Anthropic
from dotenv import load_dotenv
from registry import get_tool_schemas, execute_tool

load_dotenv()
client = Anthropic()

DEFAULT_SYSTEM = """
You are a helpful agent that can use tools to answer questions.

When you need information you don't have, use the appropriate tool.
When you need to perform calculations, use the calculator tool.
For character-counting questions, use count_letters.

Always reason before acting.
After receiving tool results, continue reasoning.

When you have enough information, provide a clear final answer.
"""


def run_agent(
    user_message: str,
    system: str = DEFAULT_SYSTEM,
    max_iters: int = 10,
    model: str = "claude-sonnet-4-5",
    verbose: bool = False,
):
    messages = [{"role": "user", "content": user_message}]
    tool_calls = []
    tools = get_tool_schemas()

    if verbose:
        print(f"\n[USER] {user_message}\n")

    for iteration in range(max_iters):
        response = client.messages.create(
            model=model,
            max_tokens=2048,
            system=system,
            tools=tools,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        if verbose:
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    print(f"[THOUGHT] {block.text}")

        if response.stop_reason == "end_turn":
            final_text = _extract_text(response.content)
            return {
                "final_text": final_text,
                "iterations": iteration + 1,
                "tool_calls": tool_calls,
                "stopped_due_to": "end_turn",
            }

        tool_results = []

        for block in response.content:
            if block.type == "tool_use":
                if verbose:
                    args_str = ", ".join(
                        f"{k}={v!r}" for k, v in block.input.items()
                    )
                    print(f"[ACTION] {block.name}({args_str})")

                result, is_error = execute_tool(block.name, block.input)

                if verbose:
                    marker = "[OBS-ERR]" if is_error else "[OBSERV]"
                    print(f"{marker} {result}\n")

                tool_calls.append({
                    "name": block.name,
                    "input": block.input,
                    "result": result,
                    "is_error": is_error,
                })

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                    "is_error": is_error,
                })

        if tool_results:
            messages.append({"role": "user", "content": tool_results})

    return {
        "final_text": "(Agent did not finish within max_iters.)",
        "iterations": max_iters,
        "tool_calls": tool_calls,
        "stopped_due_to": "max_iters",
    }


def _extract_text(content_blocks):
    parts = []
    for block in content_blocks:
        if hasattr(block, "text"):
            parts.append(block.text)
    return "\n".join(parts).strip()


if __name__ == "__main__":
    result = run_agent(
        "What is 47832 multiplied by 91245?",
        verbose=True
    )

    print(f"\n[FINAL] {result['final_text']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Tool calls: {len(result['tool_calls'])}")
    print(f"Stopped due to: {result['stopped_due_to']}")