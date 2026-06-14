"""
Stress test the agent with multiple queries.
"""

from agent import run_agent

QUERIES = [
    "What is 98765 multiplied by 4321?",
    "How many letter 'r' are in the word 'strawberry'?",
    "What is the population of Tokyo?",
    "What year is it currently?",
    "What is (25 * 4) + 100?",
]

for i, query in enumerate(QUERIES, start=1):

    print(f"\n{'=' * 60}")
    print(f"Query {i}: {query}")

    result = run_agent(query)

    print(f"Answer: {result['final_text']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Tool Calls: {len(result['tool_calls'])}")
    