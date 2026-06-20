"""
Faithfulness evaluator for RAG answers.

This file checks whether the generated answer is supported by the retrieved context.
It uses Claude as an LLM judge.
"""

import json
import re
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()

JUDGE_SYSTEM = """You are a factual accuracy evaluator. Given an answer and the context
passages it was supposed to be based on, evaluate the faithfulness of the answer.

For each factual claim in the answer:
1. Identify whether it is supported, partially supported, or unsupported by the context.
2. Quote the exact passage that supports or contradicts the claim.

Output ONLY valid JSON with this structure:
{
  "claims": [
    {
      "claim": "the claim text",
      "supported": true,
      "evidence": "the supporting passage, or NOT FOUND"
    }
  ],
  "faithfulness_score": 0.0,
  "verdict": "faithful"
}

faithfulness_score = fraction of claims that are supported.
verdict must be one of: faithful, partially_faithful, unfaithful.
Do not include markdown, explanation, or code fences.
"""


def extract_json_object(raw: str) -> dict | None:
    """
    Extract a JSON object from Claude's response.
    This fixes errors when Claude returns ```json ... ``` around the JSON.
    """

    raw = raw.strip()

    # Remove markdown code fences if present
    raw = raw.replace("```json", "").replace("```", "").strip()

    # First try direct JSON parsing
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Try to find JSON object inside extra text
    match = re.search(r"\{.*\}", raw, re.DOTALL)

    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    return None


def evaluate_faithfulness(answer: str, context_chunks: list[dict]) -> dict:
    """
    Score the faithfulness of an answer against retrieved context.
    """

    context_text = "\n\n".join(
        f"[Context {i + 1}] {chunk['text']}"
        for i, chunk in enumerate(context_chunks)
    )

    user_message = f"""
Answer to evaluate:
{answer}

Context passages used:
{context_text}
"""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=JUDGE_SYSTEM,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()

    parsed = extract_json_object(raw)

    if parsed is not None:
        return parsed

    return {
        "faithfulness_score": None,
        "verdict": "parse_error",
        "raw": raw,
    }


def evaluate_pipeline(test_queries: list[str], retriever, generator) -> list[dict]:
    """
    Run end-to-end evaluation on a list of test queries.
    """

    results = []

    for query in test_queries:
        chunks = retriever(query)
        gen_result = generator(query, chunks)
        eval_result = evaluate_faithfulness(gen_result["answer"], chunks)

        score = eval_result.get("faithfulness_score")
        verdict = eval_result.get("verdict")

        results.append(
            {
                "query": query,
                "answer": gen_result["answer"][:200],
                "n_chunks": gen_result["n_chunks_used"],
                "faithfulness": score,
                "verdict": verdict,
            }
        )

        print("\n" + "=" * 70)
        print(f"Query: {query}")
        print(f"Chunks used: {gen_result['n_chunks_used']}")

        if score is not None:
            print(f"Faithfulness: {score:.2f}")
        else:
            print("Faithfulness: N/A")

        print(f"Verdict: {verdict}")

        if verdict == "parse_error":
            print("\nRaw Claude judge response:")
            print(eval_result.get("raw"))

    return results


if __name__ == "__main__":
    from rag_tool import get_collection
    from query_rewriter import multi_query_retrieve
    from generator import generate_grounded_answer

    col = get_collection()

    retriever = lambda q: multi_query_retrieve(q, col)[:5]

    TEST_QUERIES = [
        "What is the difference between BERT and GPT architecture?",
        "How does self-consistency improve chain-of-thought prompting?",
        "What tools does Toolformer use?",
        "What is hallucination in RAG systems and how can it be reduced?",
    ]

    results = evaluate_pipeline(
        TEST_QUERIES,
        retriever,
        generate_grounded_answer,
    )

    scored_results = [
        r for r in results
        if r["faithfulness"] is not None
    ]

    if scored_results:
        avg = sum(r["faithfulness"] for r in scored_results) / len(scored_results)
        print("\n" + "=" * 70)
        print(f"Average faithfulness: {avg:.2f}")
    else:
        print("\nNo valid faithfulness scores were parsed.")