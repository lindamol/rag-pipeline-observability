"""
End-to-end demo: 10 test queries through the full RAG pipeline with evaluation.

This file runs:
1. Query rewriting
2. Multi-query retrieval from Chroma
3. Grounded answer generation with citations
4. Faithfulness evaluation
"""

from rag_tool import get_collection
from query_rewriter import multi_query_retrieve
from generator import generate_grounded_answer
from evaluator import evaluate_faithfulness


TEST_QUERIES = [
    # Easy: single document covers the topic
    "Who introduced the Transformer architecture and what year?",
    "What is masked language modeling in BERT?",

    # Medium: answer spans multiple documents
    "Compare BERT and GPT-3 in terms of their architecture and training approach.",
    "What prompting techniques improve LLM reasoning on math problems?",

    # Hard: needs synthesis
    "What are the key differences between parametric knowledge and retrieved knowledge in LLMs?",
    "Which papers from this corpus deal with aligning LLMs with human values?",

    # Edge cases
    "What is the latest iPhone model?",
    "How many parameters does GPT-3 have?",
    "Explain prompt injection with an example.",
    "What evaluation metrics exist for RAG systems?",
]


def main():
    col = get_collection()

    total_faithfulness = 0
    scored_count = 0

    print("=" * 80)
    print("RAG PIPELINE DEMO")
    print("=" * 80)

    for i, query in enumerate(TEST_QUERIES, 1):
        print("\n" + "=" * 80)
        print(f"Query {i}: {query}")
        print("=" * 80)

        # Step 1: Retrieve chunks using multi-query retrieval
        chunks = multi_query_retrieve(query, col)[:5]

        print(f"\nChunks retrieved: {len(chunks)}")

        # Step 2: Generate grounded answer
        gen_result = generate_grounded_answer(query, chunks)

        print("\nAnswer preview:")
        print(gen_result["answer"][:500] + "...")

        # Step 3: Evaluate faithfulness
        faith_result = evaluate_faithfulness(gen_result["answer"], chunks)

        score = faith_result.get("faithfulness_score")
        verdict = faith_result.get("verdict", "N/A")

        if score is not None:
            print(f"\nFaithfulness: {score:.2f}")
            total_faithfulness += score
            scored_count += 1
        else:
            print("\nFaithfulness: N/A")

        print(f"Verdict: {verdict}")

    print("\n" + "=" * 80)

    if scored_count > 0:
        avg = total_faithfulness / scored_count
        print(f"Overall average faithfulness: {avg:.2f}")
    else:
        print("No valid faithfulness scores were calculated.")

    print("=" * 80)


if __name__ == "__main__":
    main()