"""
Comparative demo: same queries with memory access.
Reveals when retrieval helps and when it may be unnecessary.
"""

from agent import run_agent


# Five test queries
QUERIES = [
    # Memory should help clearly
    "What year was the ReAct paper published and what were its key contributions?",

    # Memory might not help much because it is general knowledge
    "What is the capital of France?",

    # Memory helps by combining two sources
    "Compare BERT and GPT-3 in terms of architecture and training approach.",

    # Risk of irrelevant retrieval
    "Write me a Python function that reads a JSON file.",

    # Multi-hop: needs multiple documents
    "Which of the papers you know about deal with prompting techniques specifically?",
]


def main():
    for i, q in enumerate(QUERIES, 1):
        print(f"\n{'=' * 60}")
        print(f"Query {i}: {q}")
        print(f"{'=' * 60}")

        result = run_agent(
            q,
            verbose=True,
            max_iters=6,
        )

        calls = result["tool_calls"]

        print(f"\n[FINAL] {result['response']}")
        print(f"[STATS] {len(calls)} tool call(s)")

        for c in calls:
            print(f" -> {c['name']}({list(c['input'].keys())})")


if __name__ == "__main__":
    main()