"""
Faithfulness evaluator for RAG answers.

Option 5 enhancement:
This file uses the instrumented Anthropic client so the faithfulness
evaluation API call is logged into SQLite with cost, token usage,
latency, model name, pipeline step, and user query.
"""

import json
import re

from instrumented_client import get_instrumented_client, set_current_query

# Logs this Claude call under pipeline_step = faithfulness_eval
client = get_instrumented_client("faithfulness_eval")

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
      "supported": true | false,
      "evidence": "the supporting or contradicting passage, or 'NOT FOUND'"
    }
  ],
  "faithfulness_score": 0.0 to 1.0,
  "verdict": "faithful" | "partially_faithful" | "unfaithful"
}

faithfulness_score = fraction of claims that are supported.
Do not include markdown, explanation, or code fences.
"""


def parse_json_safely(raw: str) -> dict:
    """
    Parse JSON safely.
    This helps when Claude returns JSON inside a ```json markdown block.
    """

    raw = raw.strip()

    # Remove markdown code fences if present
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)

    except json.JSONDecodeError:
        # Try to extract only the JSON object from extra text
        match = re.search(r"\{.*\}", raw, re.DOTALL)

        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

    return {
        "faithfulness_score": None,
        "verdict": "parse_error",
        "raw": raw,
    }


def evaluate_faithfulness(
    answer: str,
    context_chunks: list[dict],
    query: str | None = None,
) -> dict:
    """
    Score the faithfulness of an answer against retrieved context.

    Enhancement 5:
    If query is provided, set_current_query(query) stores the query
    so this evaluation API call can be grouped correctly in the dashboard.
    """

    if query:
        set_current_query(query)

    context_text = "\n\n".join(
        f"[Context {i + 1}] {chunk['text']}"
        for i, chunk in enumerate(context_chunks)
    )

    user_message = (
        f"Answer to evaluate:\n{answer}\n\n"
        f"Context passages used:\n{context_text}"
    )

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=JUDGE_SYSTEM,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()

    return parse_json_safely(raw)


def evaluate_pipeline(test_queries: list[str], retriever, generator) -> list[dict]:
    """
    Run end-to-end evaluation on a list of test queries.
    """

    results = []

    for query in test_queries:
        # Store query so query_rewrite, generation, and faithfulness_eval
        # logs can be grouped under the same user query.
        set_current_query(query)

        chunks = retriever(query)

        gen_result = generator(query, chunks)

        eval_result = evaluate_faithfulness(
            answer=gen_result["answer"],
            context_chunks=chunks,
            query=query,
        )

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

        print(f"\nQuery: {query[:70]}...")
        print(f"  Chunks used: {gen_result['n_chunks_used']}")

        if score is not None:
            print(f"  Faithfulness: {score:.2f}  Verdict: {verdict}")
        else:
            print(f"  Faithfulness: N/A  Verdict: {verdict}")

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

    valid_scores = [
        r["faithfulness"]
        for r in results
        if r["faithfulness"] is not None
    ]

    if valid_scores:
        avg = sum(valid_scores) / len(valid_scores)
        print(f"\nAverage faithfulness: {avg:.2f}")
    else:
        print("\nAverage faithfulness: N/A")