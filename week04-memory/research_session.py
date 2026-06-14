"""
Interactive research session with history maintained across turns.
"""

from agent import run_agent


def run_session():
    """Run a multi-turn conversation that builds on prior context."""
    history = []

    print("Research Assistant ready. Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("[You] ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if user_input.lower() in {"quit", "exit", "q"}:
            break

        if not user_input:
            continue

        result = run_agent(
            user_input,
            history=history,
            verbose=True,
            max_iters=8,
        )

        # Update history for next turn
        history = result["history"]

        print(f"\n[Assistant] {result['response']}")
        print(
            f"(tool calls: {len(result['tool_calls'])}, "
            f"history length: {len(history)})\n"
        )


if __name__ == "__main__":
    run_session()