"""
Long-term memory store backed by Chroma.
Handles ingestion, retrieval, and persistence.
"""

import chromadb
from sample_docs import DOCUMENTS


class MemoryStore:
    def __init__(self, path: str = "./memory_db"):
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            name="agent_memory",
            metadata={"hnsw:space": "cosine"},
        )

    def ingest_documents(self, docs: list[dict]) -> int:
        """Add documents to the store. Skips existing ids."""
        existing = set(self.collection.get()["ids"])
        new_docs = [d for d in docs if d["id"] not in existing]

        if not new_docs:
            return 0

        self.collection.add(
            ids=[d["id"] for d in new_docs],
            documents=[d["text"] for d in new_docs],
            metadatas=[d["metadata"] for d in new_docs],
        )

        return len(new_docs)

    def add_memory(self, memory_id: str, text: str, metadata: dict | None = None) -> None:
        """Add or update a single memory."""
        existing = self.collection.get(ids=[memory_id])["ids"]

        if existing:
            self.collection.update(
                ids=[memory_id],
                documents=[text],
                metadatas=[metadata or {}],
            )
        else:
            self.collection.add(
                ids=[memory_id],
                documents=[text],
                metadatas=[metadata or {}],
            )

    def recall(self, query: str, n_results: int = 5) -> list[dict]:
        """Return top-N memories most similar to the query."""
        total_count = self.collection.count()

        if total_count == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(n_results, total_count),
        )

        if not results["documents"][0]:
            return []

        return [
            {
                "text": doc,
                "id": id_,
                "metadata": meta,
                "distance": dist,
            }
            for doc, id_, meta, dist in zip(
                results["documents"][0],
                results["ids"][0],
                results["metadatas"][0],
                results["distances"][0],
            )
        ]

    def count(self) -> int:
        return self.collection.count()


if __name__ == "__main__":
    store = MemoryStore()
    added = store.ingest_documents(DOCUMENTS)

    print(f"Ingested {added} documents. Total: {store.count()}")

    results = store.recall("how do transformers handle attention?", n_results=3)

    print("\nTop matches for attention:")
    for r in results:
        print(f"[{r['distance']:.3f}] {r['id']}: {r['text'][:100]}...")