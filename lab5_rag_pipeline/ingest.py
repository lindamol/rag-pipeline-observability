"""
Ingestion pipeline: load, chunk, embed, and index documents.
"""

from pathlib import Path
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter


def ingest_directory(
    doc_dir: str = "./documents",
    db_path: str = "./rag_db",
    collection_name: str = "knowledge_base",
    chunk_size: int = 500,
    chunk_overlap: int = 80,
    reset: bool = False,
) -> chromadb.Collection:
    """
    Load all .txt files, split them into chunks, and store them in Chroma.
    """

    client = chromadb.PersistentClient(path=db_path)

    if reset:
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )

    doc_paths = list(Path(doc_dir).glob("*.txt"))

    if not doc_paths:
        raise FileNotFoundError(f"No .txt files found in {doc_dir}")

    existing_ids = set(collection.get()["ids"])
    added = 0

    for doc_path in sorted(doc_paths):
        text = doc_path.read_text().strip()
        chunks = splitter.split_text(text)

        for chunk_idx, chunk in enumerate(chunks):
            chunk_id = f"{doc_path.stem}_c{chunk_idx}"

            if chunk_id in existing_ids:
                continue

            collection.add(
                ids=[chunk_id],
                documents=[chunk],
                metadatas=[
                    {
                        "source": doc_path.name,
                        "stem": doc_path.stem,
                        "chunk_index": chunk_idx,
                        "total_chunks": len(chunks),
                        "char_count": len(chunk),
                    }
                ],
            )

            added += 1

    print(
        f"Ingested {added} new chunks. "
        f"Total: {collection.count()} chunks from {len(doc_paths)} files."
    )

    return collection


if __name__ == "__main__":
    col = ingest_directory(reset=True)

    results = col.query(
        query_texts=["how does attention mechanism work"],
        n_results=3,
    )

    print("\nTest retrieval: attention mechanism")

    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        print(f"[{meta['source']}] {doc[:100]}...")