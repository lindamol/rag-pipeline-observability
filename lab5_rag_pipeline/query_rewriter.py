"""
Multi-query rewriting for improved retrieval coverage.
This file generates different versions of a user query and retrieves results for each.
"""

import json
import re
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()

REWRITE_SYSTEM = """Generate 3 alternative search queries for the given user question.
Each variant should rephrase the question differently to maximize retrieval coverage.
Output ONLY a JSON array of 3 strings. No explanation, no markdown.

Example:
["transformer attention layers", "self-attention in neural networks", "multi-head attention mechanism"]
"""


def extract_json_array(raw: str) -> list[str] | None:
    """
    Try to extract a JSON array from Claude's response.
    This helps if Claude adds extra text or markdown accidentally.
    """

    raw = raw.strip()

    # Remove markdown code fences if present
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass

    # Try to find the first JSON-looking array inside the text
    match = re.search(r"\[.*\]", raw, re.DOTALL)

    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, list):
                return parsed
        except json.JSONDecodeError:
            pass

    return None


def generate_query_variants(query: str) -> list[str]:
    """
    Generate 3 rephrased versions of the original query.
    Returns original query + 3 generated variants.
    """

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        system=REWRITE_SYSTEM,
        messages=[{"role": "user", "content": query}],
    )

    raw = response.content[0].text.strip()

    print("RAW CLAUDE RESPONSE:", raw)

    variants = extract_json_array(raw)

    if variants:
        clean_variants = []

        for item in variants:
            if isinstance(item, str) and item.strip():
                clean_variants.append(item.strip())

        # Return original query + only 3 variants
        return [query] + clean_variants[:3]

    print("Could not parse Claude response as JSON. Using original query only.")
    return [query]


def multi_query_retrieve(query: str, collection, n_per_query: int = 4) -> list[dict]:
    """
    Retrieve results for all query variants.
    Deduplicate by chunk id.
    Return merged results sorted by best similarity score.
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
                    "matched_query": variant,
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
            f"{r['text'][:100]}..."
        )