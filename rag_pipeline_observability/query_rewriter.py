"""
Multi-query rewriting for improved retrieval coverage.

Option 5 enhancement:
This file now uses the instrumented Anthropic client so the query rewriting
API call is logged into SQLite with cost, token usage, latency, model name,
and pipeline step.
"""

import json
import re
from instrumented_client import get_instrumented_client

# Logs this Claude call under pipeline_step = query_rewrite
client = get_instrumented_client("query_rewrite")

REWRITE_SYSTEM = """Generate 3 alternative search queries for the given user question.
Each variant should rephrase the question differently to maximize coverage.
Output ONLY a JSON array of 3 strings. No explanation, no markdown.
Example: ["transformer attention layers", "self-attention in neural networks", "multi-head attention mechanism"]"""


def generate_query_variants(query: str) -> list[str]:
    """
    Generate 3 rephrased versions of the query.

    Returns:
        Original query + 3 rewritten variants.
    """

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        system=REWRITE_SYSTEM,
        messages=[{"role": "user", "content": query}],
    )

    raw = response.content[0].text.strip()
    print(f"Raw rewrite response: {raw}")

    try:
        variants = json.loads(raw)

    except json.JSONDecodeError:
        # Sometimes Claude may return markdown or extra text around the JSON.
        # This extracts only the JSON array part.
        match = re.search(r"\[.*\]", raw, re.DOTALL)

        if match:
            try:
                variants = json.loads(match.group(0))
            except json.JSONDecodeError:
                variants = []
        else:
            variants = []

    # Keep only valid string variants
    variants = [v for v in variants if isinstance(v, str)]

    # If Claude does not return exactly 3 valid variants, use safe fallback variants.
    if len(variants) != 3:
        print("Warning: Could not get exactly 3 valid variants. Using fallback variants.")

        variants = [
            f"{query} key concepts",
            f"{query} related research documents",
            f"{query} explanation and examples",
        ]

    return [query] + variants


def multi_query_retrieve(query: str, collection, n_per_query: int = 4) -> list[dict]:
    """
    Retrieve results for all query variants and deduplicate by chunk id.

    Steps:
    1. Generate 3 query variants using Claude Haiku.
    2. Search Chroma using the original query and the 3 variants.
    3. Merge all retrieved chunks.
    4. Remove duplicate chunks by chunk id.
    5. Sort by best similarity score.
    """

    variants = generate_query_variants(query)

    print(f"\nQuery variants: {variants}")

    seen_ids = {}

    for variant in variants:
        results = collection.query(
            query_texts=[variant],
            n_results=n_per_query,
        )

        for doc, id_, meta, dist in zip(
            results["documents"][0],
            results["ids"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            score = 1 - dist

            if id_ not in seen_ids or score > seen_ids[id_]["score"]:
                seen_ids[id_] = {
                    "text": doc,
                    "id": id_,
                    "meta": meta,
                    "score": score,
                }

    merged = sorted(
        seen_ids.values(),
        key=lambda x: x["score"],
        reverse=True,
    )

    return merged[:8]


if __name__ == "__main__":
    import chromadb

    client_db = chromadb.PersistentClient(path="./rag_db")
    col = client_db.get_collection("knowledge_base")

    query = "how do language models learn to reason step by step"

    results = multi_query_retrieve(query, col)

    print(f"\nRetrieved {len(results)} unique chunks:")

    for r in results:
        print(
            f"[{r['score']:.2f}] "
            f"{r['meta']['source']}: "
            f"{r['text'][:80]}..."
        )