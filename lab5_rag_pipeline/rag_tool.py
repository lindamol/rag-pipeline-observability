"""
RAG search tool for the agent.
This version uses multi-query retrieval from query_rewriter.py.
"""

import chromadb
from query_rewriter import multi_query_retrieve

_collection = None


def get_collection(db_path: str = "./rag_db", name: str = "knowledge_base"):
    """
    Connect to the existing Chroma collection.
    This collection was created by ingest.py.
    """
    global _collection

    if _collection is None:
        client = chromadb.PersistentClient(path=db_path)
        _collection = client.get_collection(name)

    return _collection


def search_knowledge_base(
    query: str,
    n_results: int = 5,
    source_filter: str | None = None,
) -> str:
    """
    Search the knowledge base for chunks similar to the query.

    This uses multi-query retrieval:
    1. Original query is sent to Claude Haiku.
    2. Claude creates 3 query variants.
    3. Chroma searches using all query versions.
    4. Duplicate chunks are removed.
    5. Best results are returned with source and similarity score.
    """

    col = get_collection()

    # Use multi-query retrieval
    results = multi_query_retrieve(
        query=query,
        collection=col,
        n_per_query=n_results,
    )

    # Optional source filter
    if source_filter:
        results = [
            r for r in results
            if r["meta"].get("stem") == source_filter
        ]

    if not results:
        return "No relevant documents found."

    lines = [f"Found {len(results[:n_results])} relevant chunks:\n"]

    for i, r in enumerate(results[:n_results], 1):
        source = r["meta"]["source"]
        chunk_idx = r["meta"]["chunk_index"]
        score = r["score"]
        text = r["text"]

        lines.append(
            f"[Context {i} | Source: {source}, chunk {chunk_idx} | "
            f"Similarity: {score:.2f}]\n{text}\n"
        )

    return "\n".join(lines)


SEARCH_TOOL = {
    "name": "search_knowledge_base",
    "description": (
        "Search the knowledge base of AI research documents. "
        "Use for any question about transformer architectures, BERT, GPT, "
        "chain-of-thought prompting, RAG, ReAct, agents, RLHF, Constitutional AI, "
        "hallucination, prompt injection, or embedding models. "
        "The tool returns relevant text passages with source citations. "
        "Always call this before answering domain questions."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "Descriptive search query, 5-15 words. "
                    "Use full concepts, for example: "
                    "'transformer multi-head attention mechanism' "
                    "instead of only 'attention'."
                ),
            },
            "n_results": {
                "type": "integer",
                "description": "Number of chunks to return, usually 1-8.",
                "default": 5,
            },
            "source_filter": {
                "type": "string",
                "description": (
                    "Optional filename stem to restrict search to one document. "
                    "Example: 'bert_pretraining' searches only bert_pretraining.txt."
                ),
            },
        },
        "required": ["query"],
    },
}


if __name__ == "__main__":
    result = search_knowledge_base(
        query="What is chain-of-thought prompting?",
        n_results=5,
    )

    print(result)