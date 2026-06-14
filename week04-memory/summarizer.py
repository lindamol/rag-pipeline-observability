"""
Rolling summarization for short-term memory management.
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

client = Anthropic()


def estimate_tokens(messages: list[dict]) -> int:
    """Rough token estimate: approximately 4 characters per token."""
    total_chars = sum(
        len(str(m.get("content", ""))) for m in messages
    )
    return total_chars // 4


def format_for_summary(messages: list[dict]) -> str:
    """Convert messages to readable text for summarization."""
    lines = []

    for m in messages:
        role = m.get("role", "unknown").upper()
        content = m.get("content", "")

        if isinstance(content, list):
            text_parts = [
                b.get("text", "") if isinstance(b, dict)
                else (b.text if hasattr(b, "text") else "")
                for b in content
            ]
            content = " ".join(p for p in text_parts if p)

        lines.append(f"{role}: {str(content)[:500]}")

    return "\n".join(lines)


def maybe_summarize(
    messages: list[dict],
    threshold_tokens: int = 3000,
    keep_recent: int = 4,
) -> list[dict]:
    """
    If messages exceed threshold, compress old turns into a summary.
    Always keeps the most recent keep_recent turns verbatim.
    Returns a possibly shortened messages list.
    """

    if estimate_tokens(messages) <= threshold_tokens:
        return messages

    # Split: compress older turns, keep recent verbatim
    to_compress = messages[:-keep_recent] if len(messages) > keep_recent else []
    to_keep = messages[-keep_recent:]

    if not to_compress:
        return messages

    conversation_text = format_for_summary(to_compress)

    summary_response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=400,
        messages=[
            {
                "role": "user",
                "content": (
                    "Summarize this conversation segment concisely. "
                    "Preserve: user goals, decisions made, facts shared, open questions. "
                    "Omit pleasantries and repetition.\n\n"
                    f"Conversation:\n{conversation_text}"
                ),
            }
        ],
    )

    summary = summary_response.content[0].text

    # Return summary as a single context message plus recent turns
    return [
        {
            "role": "user",
            "content": f"<conversation_summary>\n{summary}\n</conversation_summary>",
        },
        {
            "role": "assistant",
            "content": "I have reviewed the conversation summary and will continue from there.",
        },
        *to_keep,
    ]


if __name__ == "__main__":
    # Test with a synthetic long history
    test_messages = [
        {"role": "user", "content": "Tell me about transformer architectures."},
        {"role": "assistant", "content": "Transformers use self-attention..."},
        {"role": "user", "content": "What about BERT specifically?"},
        {"role": "assistant", "content": "BERT uses bidirectional attention..."},
        {"role": "user", "content": "And GPT?"},
        {"role": "assistant", "content": "GPT is decoder-only..."},
        {"role": "user", "content": "What are the key differences?"},
    ]

    print(f"Before: {len(test_messages)} messages, ~{estimate_tokens(test_messages)} tokens")

    compressed = maybe_summarize(
        test_messages,
        threshold_tokens=20,
        keep_recent=2,
    )

    print(f"After: {len(compressed)} messages, ~{estimate_tokens(compressed)} tokens")
    print(f"Summary: {compressed[0]['content'][:300]}")