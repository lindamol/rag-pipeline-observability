"""
User facts manager: persist user facts to disk.

Facts are stored in the Chroma collection with type=user_fact.
This module provides a clean API on top of that.
"""

import json
from pathlib import Path

from memory_store import MemoryStore


FACTS_CACHE = Path("./user_facts.json")


def load_facts() -> dict:
    """Load saved user facts from disk."""
    if FACTS_CACHE.exists():
        return json.loads(FACTS_CACHE.read_text())

    return {}


def save_fact(key: str, value: str) -> None:
    """Save a user fact to disk and to the vector store."""
    facts = load_facts()
    facts[key] = value

    FACTS_CACHE.write_text(json.dumps(facts, indent=2))

    # Also add to vector store for semantic recall
    store = MemoryStore()
    store.add_memory(
        memory_id=f"fact_{key}",
        text=f"User preference/fact: {key} = {value}",
        metadata={"type": "user_fact", "key": key},
    )


def get_facts_summary() -> str:
    """Return a formatted string of all known user facts."""
    facts = load_facts()

    if not facts:
        return "No user facts stored yet."

    lines = ["Known user facts:"]

    for k, v in facts.items():
        lines.append(f" - {k}: {v}")

    return "\n".join(lines)


def inject_facts_into_system(base_system: str) -> str:
    """Prepend known user facts to the system prompt."""
    facts_str = get_facts_summary()

    if "No user facts" in facts_str:
        return base_system

    return f"{facts_str}\n\n{base_system}"