"""
Generate 15 sample documents covering AI topics.
Run once to populate the documents/ directory.
"""

from pathlib import Path

DOCS = {
    "transformer_architecture.txt": """
The Transformer architecture, introduced by Vaswani et al. in 2017, changed natural
language processing by using self-attention instead of recurrence or convolution.
A Transformer contains encoder and decoder layers built from multi-head attention
and feed-forward networks. Multi-head attention allows the model to focus on
different parts of the input sequence at the same time. Positional encoding is added
because attention alone does not understand word order.
""",

    "bert_pretraining.txt": """
BERT, released by Google in 2018, stands for Bidirectional Encoder Representations
from Transformers. It uses masked language modeling, where some words are hidden
and the model learns to predict them. BERT also used next sentence prediction during
pretraining. BERT is bidirectional, which means it can look at context from both
left and right sides of a word.
""",

    "gpt_scaling.txt": """
GPT-3 was released by OpenAI in 2020 and has 175 billion parameters. GPT models are
left-to-right language models that generate text by predicting the next token.
GPT-3 showed strong few-shot learning, where the model can perform tasks from only
a few examples in the prompt.
""",

    "chain_of_thought.txt": """
Chain-of-thought prompting improves reasoning by asking the model to produce
intermediate reasoning steps before the final answer. It is useful for arithmetic,
commonsense, and symbolic reasoning tasks. Zero-shot chain-of-thought uses phrases
like let's think step by step to encourage reasoning.
""",

    "react_agents.txt": """
ReAct means Reasoning and Acting. It is a prompting method where an agent alternates
between thoughts, actions, and observations. The agent thinks about what to do,
calls a tool, and observes the result. This helps solve tasks that need external
information or actions.
""",

    "retrieval_augmented_generation.txt": """
Retrieval-Augmented Generation, or RAG, combines information retrieval with text
generation. A retriever searches a document collection for relevant passages, and
a generator uses those passages to answer the user's question. RAG helps reduce
hallucination because answers can be grounded in retrieved context.
""",

    "self_consistency.txt": """
Self-consistency is a decoding strategy for chain-of-thought prompting. Instead of
using only one reasoning path, the model samples multiple reasoning paths and chooses
the most common answer. This improves reasoning performance.
""",

    "constitutional_ai.txt": """
Constitutional AI is an approach developed by Anthropic to train AI systems to be
helpful, harmless, and honest. It uses a set of written principles called a
constitution. The model critiques and revises its own answers using these principles.
""",

    "toolformer.txt": """
Toolformer teaches language models to use external tools through self-supervised
learning. The model learns when to call tools such as calculators, search engines,
translation systems, and calendar tools.
""",

    "generative_agents.txt": """
Generative agents are LLM-based agents that simulate believable human behavior.
They store memories, retrieve relevant past experiences, and reflect on those
memories to form higher-level insights.
""",

    "attention_mechanism.txt": """
The attention mechanism computes a weighted sum of values based on the similarity
between queries and keys. Self-attention allows each token to attend to other tokens
in the same sequence. Multi-head attention uses several attention heads so the model
can learn different relationships in the text.
""",

    "rlhf.txt": """
Reinforcement Learning from Human Feedback, or RLHF, aligns language models with
human preferences. The process usually includes supervised fine-tuning, training a
reward model from human preference data, and optimizing the model using reinforcement
learning.
""",

    "prompt_injection.txt": """
Prompt injection is an attack where malicious instructions are placed inside user
input or retrieved documents. Direct injection happens when the user gives the
malicious instruction. Indirect injection happens when the malicious instruction is
inside external content retrieved by the agent.
""",

    "embedding_models.txt": """
Embedding models convert text into dense vectors. Texts with similar meanings should
have similar vectors. Embeddings are used in semantic search, RAG, clustering,
classification, and anomaly detection.
""",

    "hallucination.txt": """
LLM hallucination means the model generates information that is incorrect or not
supported by the provided context. In RAG systems, hallucination can happen when
retrieval fails or when the model ignores the retrieved context. Faithfulness
evaluation checks whether claims in the answer are supported by the context.
"""
}

def main():
    doc_dir = Path("documents")
    doc_dir.mkdir(exist_ok=True)

    for filename, content in DOCS.items():
        (doc_dir / filename).write_text(content.strip())

    print(f"Created {len(DOCS)} documents in {doc_dir}/")

if __name__ == "__main__":
    main()