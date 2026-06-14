"""
Memory recall and remember tools for the agent.
"""

from memory_store import MemoryStore

_store: MemoryStore | None = None


def get_store() -> MemoryStore:
    """Create or reuse the memory store."""
    global _store

    if _store is None:
        _store = MemoryStore()

        from sample_docs import DOCUMENTS

        _store.ingest_documents(DOCUMENTS)

    return _store


def recall_memory(query: str, n_results: int = 4) -> str:
    """Search long-term memory for relevant context."""
    store = get_store()
    results = store.recall(query, n_results=n_results)

    if not results:
        return "No relevant memories found."

    lines = [f"Found {len(results)} relevant memories:\n"]

    for i, r in enumerate(results, 1):
        similarity = 1 - r["distance"]
        meta_str = ", ".join(f"{k}={v}" for k, v in r["metadata"].items())

        lines.append(
            f"{i}. [similarity={similarity:.2f}] [{meta_str}]\n"
            f"   {r['text'][:300]}..."
        )

    return "\n".join(lines)


def remember_fact(fact: str, fact_id: str, tags: str = "") -> str:
    """Save a user fact or decision to long-term memory."""
    store = get_store()
    metadata = {"type": "user_fact", "tags": tags}

    store.add_memory(
        memory_id=fact_id,
        text=fact,
        metadata=metadata,
    )

    return f"Remembered: {fact}"


RECALL_TOOL = {
    "name": "recall_memory",
    "description": (
        "Search long-term memory for relevant context about a topic. "
        "Use this when the user asks about something discussed before, "
        "you need background knowledge from stored documents, "
        "or you want to check what is known about a topic before answering. "
        "Returns the most semantically similar stored memories."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "What to search for. Use a descriptive phrase, not only keywords. "
                    "Example: 'transformer attention mechanism'."
                ),
            },
            "n_results": {
                "type": "integer",
                "description": "Number of results to return. Default is 4.",
                "default": 4,
            },
        },
        "required": ["query"],
    },
}


REMEMBER_TOOL = {
    "name": "remember_fact",
    "description": (
        "Save an important fact, user preference, or decision to long-term memory. "
        "Use when the user shares something worth keeping across sessions: "
        "preferences, project details, decisions made, or background information."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "fact": {
                "type": "string",
                "description": "The fact to remember.",
            },
            "fact_id": {
                "type": "string",
                "description": "Unique identifier in snake_case. Example: user_answer_style.",
            },
            "tags": {
                "type": "string",
                "description": "Comma-separated tags. Example: preference,style.",
            },
        },
        "required": ["fact", "fact_id"],
    },
}