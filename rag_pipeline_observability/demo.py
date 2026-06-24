"""
End-to-end demo with Enhancement 5 observability logging.

This demo runs 10 test queries through the RAG pipeline and logs every
Anthropic API call into SQLite for cost and latency analysis.

For each query, the pipeline logs:
1. query_rewrite
2. generation
3. faithfulness_eval

It also:
- prints faithfulness results
- prints cost and latency summary from SQLite
- identifies the most expensive pipeline step
- saves demo results to outputs/demo_results.json
"""

import json
import os
import sqlite3
from datetime import datetime

from rag_tool import get_collection
from query_rewriter import multi_query_retrieve
from generator import generate_grounded_answer
from evaluator import evaluate_faithfulness
from instrumented_client import reset_logs, set_current_query, DB_PATH


TEST_QUERIES = [
    # Easy: single document covers the topic
    "Who introduced the Transformer architecture and what year?",
    "What is masked language modeling in BERT?",

    # Medium: answer spans multiple documents
    "Compare BERT and GPT-3 in terms of their architecture and training approach.",
    "What prompting techniques improve LLM reasoning on math problems?",

    # Hard: needs synthesis and is not explicitly stated
    "What are the key differences between parametric knowledge and retrieved knowledge in LLMs?",
    "Which papers from this corpus deal with aligning LLMs with human values?",

    # Edge cases
    "What is the latest iPhone model?",
    "How many parameters does GPT-3 have?",
    "Explain prompt injection with an example.",
    "What evaluation metrics exist for RAG systems?",
]


def print_observability_summary() -> None:
    """
    Print a simple cost and latency summary from SQLite.
    This helps identify which pipeline step costs the most.
    """

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT
            COUNT(*),
            SUM(cost_usd),
            AVG(latency_seconds)
        FROM api_call_logs
        """
    )

    total_calls, total_cost, avg_latency = cur.fetchone()

    total_cost = total_cost or 0.0
    avg_latency = avg_latency or 0.0

    print("\n" + "=" * 70)
    print("OBSERVABILITY SUMMARY")
    print("=" * 70)
    print(f"Total API calls logged: {total_calls}")
    print(f"Total estimated cost: ${total_cost:.6f}")
    print(f"Average API latency: {avg_latency:.2f} seconds")

    print("\nCost by pipeline step:")

    cur.execute(
        """
        SELECT
            pipeline_step,
            COUNT(*) AS call_count,
            SUM(input_tokens) AS total_input_tokens,
            SUM(output_tokens) AS total_output_tokens,
            SUM(cost_usd) AS total_cost,
            AVG(latency_seconds) AS avg_latency
        FROM api_call_logs
        GROUP BY pipeline_step
        ORDER BY total_cost DESC
        """
    )

    rows = cur.fetchall()

    summary_rows = []

    for row in rows:
        step, call_count, input_tokens, output_tokens, cost, latency = row

        input_tokens = input_tokens or 0
        output_tokens = output_tokens or 0
        cost = cost or 0.0
        latency = latency or 0.0

        summary_rows.append(
            {
                "pipeline_step": step,
                "call_count": call_count,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cost_usd": cost,
                "avg_latency_seconds": latency,
            }
        )

        print(
            f"- {step}: "
            f"calls={call_count}, "
            f"input_tokens={input_tokens}, "
            f"output_tokens={output_tokens}, "
            f"cost=${cost:.6f}, "
            f"avg_latency={latency:.2f}s"
        )

    most_expensive_step = None

    if rows:
        most_expensive_step = rows[0][0]
        print(f"\nMost expensive pipeline step: {most_expensive_step}")

    conn.close()

    return {
        "total_calls": total_calls,
        "total_cost": total_cost,
        "avg_latency": avg_latency,
        "cost_by_step": summary_rows,
        "most_expensive_step": most_expensive_step,
    }


def main():
    """
    Run the 10-query RAG demo with observability logging enabled.
    """

    reset_logs()

    col = get_collection()
    retriever = lambda q: multi_query_retrieve(q, col)[:5]

    total_faith = 0
    n_scored = 0
    results = []

    print("=" * 70)
    print("RAG Pipeline Demo with Cost and Latency Observability")
    print("=" * 70)
    print("Old observability logs cleared.")
    print(f"SQLite log database: {DB_PATH}")

    for i, query in enumerate(TEST_QUERIES, 1):
        print("\n" + "-" * 70)
        print(f"Query {i}: {query}")

        # Store the current query so all API calls can be grouped by query.
        set_current_query(query)

        # Step 1: Retrieval with query rewriting
        chunks = retriever(query)

        # Step 2: Grounded answer generation
        gen = generate_grounded_answer(query, chunks)

        # Step 3: Faithfulness evaluation
        faith = evaluate_faithfulness(
            gen["answer"],
            chunks,
            query=query,
        )

        score = faith.get("faithfulness_score")
        verdict = faith.get("verdict", "N/A")

        print(f"  Chunks retrieved: {len(chunks)}")

        if score is not None:
            print(f"  Faithfulness: {score:.2f} ({verdict})")
            total_faith += score
            n_scored += 1
        else:
            print(f"  Faithfulness: N/A ({verdict})")

        print(f"  Answer preview: {gen['answer'][:200]}...")

        results.append(
            {
                "query_number": i,
                "query": query,
                "answer": gen["answer"],
                "answer_preview": gen["answer"][:200],
                "chunks_retrieved": len(chunks),
                "sources": [chunk["meta"]["source"] for chunk in chunks],
                "faithfulness": score,
                "verdict": verdict,
            }
        )

    if n_scored:
        average_faithfulness = total_faith / n_scored
        print(f"\nOverall average faithfulness: {average_faithfulness:.2f}")
    else:
        average_faithfulness = None
        print("\nOverall average faithfulness: N/A")

    observability_summary = print_observability_summary()

    os.makedirs("outputs", exist_ok=True)

    output_data = {
        "timestamp": datetime.now().isoformat(),
        "total_queries": len(TEST_QUERIES),
        "average_faithfulness": average_faithfulness,
        "observability_summary": observability_summary,
        "results": results,
    }

    with open("outputs/demo_results.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print("\nSaved demo results to outputs/demo_results.json")
    print("API call logs saved to observability_logs.sqlite3")


if __name__ == "__main__":
    main()