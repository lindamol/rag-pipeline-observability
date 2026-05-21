"""
v1: Baseline solver.
No CoT, no reasoning scaffolding.
"""

import re
from llm import call


SYSTEM = """You are a math problem solver.
Read the problem and provide ONLY the final numerical answer.
Do not show your work.
Reply with just an integer.
"""


def solve(question: str) -> dict:

    response = call(
        prompt=question,
        system=SYSTEM,
        temperature=0.0,
        max_tokens=50,
    )

    answer = parse_answer(response)

    return {
        "answer": answer,
        "raw": response
    }


def parse_answer(text: str):

    match = re.search(r"-?\d+", text.replace(",", ""))

    if match:
        try:
            return int(match.group())
        except ValueError:
            return None

    return None


def run_all():

    from problems import get_problems

    results = []

    for p in get_problems():

        r = solve(p["question"])

        correct = (r["answer"] == p["answer"])

        results.append({
            "id": p["id"],
            "difficulty": p["difficulty"],
            "expected": p["answer"],
            "got": r["answer"],
            "correct": correct,
        })

        print(
            f"{p['id']} ({p['difficulty']}): "
            f"got {r['answer']}, expected {p['answer']} "
            f"{'OK' if correct else 'FAIL'}"
        )

    return results


if __name__ == "__main__":

    print("=== v1 Baseline ===")

    results = run_all()

    correct = sum(1 for r in results if r["correct"])

    print(
        f"\nAccuracy: {correct}/{len(results)} "
        f"= {correct/len(results)*100:.0f}%"
    )