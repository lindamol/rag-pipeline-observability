"""
Grounded generation with source citation.

Option 5 enhancement:
This file uses the instrumented Anthropic client so the answer generation
API call is logged into SQLite with cost, token usage, latency, model name,
pipeline step, and user query.
"""

from instrumented_client import get_instrumented_client, set_current_query

# Logs this Claude call under pipeline_step = generation
client = get_instrumented_client("generation")

GENERATION_SYSTEM = """You are a precise research assistant. Generate answers using ONLY
the provided context passages. Follow these rules without exception:

1. Every factual claim must be supported by a passage. Cite it as [Context N] immediately
   after the claim.
2. If multiple passages support a claim, cite all of them: [Context 1][Context 3].
3. At the end of your answer, add a Sources section listing: [N] filename, chunk M.
4. If the context does not contain information to answer a part of the question, say
   "The provided context does not cover X" for that part.
5. Do not add information from outside the provided context."""


def build_context_block(chunks: list[dict]) -> str:
    """
    Format retrieved chunks into a numbered context block.
    """

    sections = []

    for i, chunk in enumerate(chunks, 1):
        source = chunk["meta"]["source"]
        chunk_idx = chunk["meta"]["chunk_index"]
        text = chunk["text"]

        sections.append(
            f"[Context {i} | {source}, chunk {chunk_idx}]\n{text}"
        )

    return "\n\n".join(sections)


def generate_grounded_answer(query: str, chunks: list[dict]) -> dict:
    """
    Generate a grounded, cited answer from retrieved chunks.

    Enhancement 5:
    set_current_query(query) stores the query so the observability logs
    can connect this generation call to the correct user question.
    """

    # Store the current query for observability logging
    set_current_query(query)

    context_block = build_context_block(chunks)

    user_message = f"""
Context passages:
{context_block}

Question:
{query}
"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1500,
        system=GENERATION_SYSTEM,
        messages=[{"role": "user", "content": user_message}],
    )

    answer = response.content[0].text

    return {
        "answer": answer,
        "n_chunks_used": len(chunks),
        "sources": [c["meta"]["source"] for c in chunks],
    }


if __name__ == "__main__":
    from rag_tool import get_collection
    from query_rewriter import multi_query_retrieve

    query = "What is constitutional AI and how does it differ from standard RLHF?"

    # Important: set query before retrieval too.
    # This helps query_rewrite and generation logs connect to the same user query.
    set_current_query(query)

    col = get_collection()

    chunks = multi_query_retrieve(query, col)[:5]

    result = generate_grounded_answer(query, chunks)

    print("\n[QUESTION]")
    print(query)

    print("\n[ANSWER]")
    print(result["answer"])

    print("\n[NUMBER OF CHUNKS USED]")
    print(result["n_chunks_used"])

    print("\n[SOURCES]")
    print(result["sources"])