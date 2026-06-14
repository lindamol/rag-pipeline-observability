"""Sample research documents for the memory store."""

DOCUMENTS = [
    {
        "id": "doc_001",
        "title": "Attention Is All You Need",
        "text": (
            "Vaswani et al. (2017) introduced the Transformer architecture. "
            "It replaces recurrent layers entirely with self-attention mechanisms. "
            "Multi-head attention allows the model to attend to different representation "
            "subspaces simultaneously. The architecture uses positional encodings to "
            "inject sequence order information. On machine translation benchmarks, "
            "Transformers achieved state-of-the-art results with significantly less "
            "training time than recurrent or convolutional models."
        ),
        "metadata": {"year": 2017, "topic": "architecture", "authors": "Vaswani et al."},
    },
    {
        "id": "doc_002",
        "title": "BERT: Pre-training of Deep Bidirectional Transformers",
        "text": (
            "Devlin et al. (2018) introduced BERT, which pre-trains deep bidirectional "
            "representations by jointly conditioning on both left and right context. "
            "BERT uses masked language modeling and next sentence prediction as "
            "pre-training objectives. Fine-tuning on downstream tasks achieves strong "
            "results with minimal task-specific architecture changes. BERT set new records "
            "on 11 NLP benchmarks upon release."
        ),
        "metadata": {"year": 2018, "topic": "pre-training", "authors": "Devlin et al."},
    },
    {
        "id": "doc_003",
        "title": "GPT-3: Language Models are Few-Shot Learners",
        "text": (
            "Brown et al. (2020) showed that scaling language models to 175 billion "
            "parameters enables strong few-shot learning without gradient updates. "
            "GPT-3 uses a decoder-only Transformer with 96 attention layers. It performs "
            "well on diverse tasks given only a few examples in the prompt. "
            "The paper introduces zero-shot, one-shot, and few-shot evaluation settings."
        ),
        "metadata": {"year": 2020, "topic": "scaling", "authors": "Brown et al."},
    },
    {
        "id": "doc_004",
        "title": "Chain-of-Thought Prompting Elicits Reasoning",
        "text": (
            "Wei et al. (2022) demonstrated that prompting LLMs to produce intermediate "
            "reasoning steps improves performance on math, logic, and commonsense reasoning. "
            "Zero-shot CoT adds 'Let's think step by step' to trigger reasoning without examples. "
            "CoT is most effective in larger models and shows emergent behavior at scale."
        ),
        "metadata": {"year": 2022, "topic": "prompting", "authors": "Wei et al."},
    },
    {
        "id": "doc_005",
        "title": "ReAct: Synergizing Reasoning and Acting",
        "text": (
            "Yao et al. (2022) introduced ReAct, a prompting paradigm that interleaves "
            "reasoning traces and task-specific actions. The agent generates a Thought, "
            "takes an Action, and observes the result before repeating. ReAct outperforms "
            "chain-of-thought and action-only baselines on question answering and "
            "fact verification tasks requiring external knowledge retrieval."
        ),
        "metadata": {"year": 2022, "topic": "agents", "authors": "Yao et al."},
    },
    {
        "id": "doc_006",
        "title": "Retrieval-Augmented Generation (RAG)",
        "text": (
            "Lewis et al. (2020) proposed RAG, combining parametric memory with "
            "non-parametric memory. A retriever fetches relevant passages from a document "
            "index, and a generator conditions on both the query and retrieved passages. "
            "RAG helps knowledge-intensive tasks and allows updating knowledge without retraining."
        ),
        "metadata": {"year": 2020, "topic": "retrieval", "authors": "Lewis et al."},
    },
    {
        "id": "doc_007",
        "title": "Self-Consistency Improves Chain of Thought",
        "text": (
            "Wang et al. (2022) introduced self-consistency, a decoding strategy that "
            "samples multiple reasoning paths and takes the majority vote. It improves "
            "chain-of-thought performance on arithmetic and commonsense reasoning without "
            "additional training, but requires multiple inference calls."
        ),
        "metadata": {"year": 2022, "topic": "prompting", "authors": "Wang et al."},
    },
    {
        "id": "doc_008",
        "title": "Constitutional AI: Harmlessness from AI Feedback",
        "text": (
            "Bai et al. (2022) from Anthropic introduced Constitutional AI, a method "
            "for training helpful, harmless, and honest AI systems. A set of principles "
            "guides supervised learning and RLHF. The model critiques and revises its own outputs."
        ),
        "metadata": {"year": 2022, "topic": "alignment", "authors": "Bai et al."},
    },
    {
        "id": "doc_009",
        "title": "Toolformer: LLMs Can Teach Themselves to Use Tools",
        "text": (
            "Schick et al. (2023) showed that LLMs can learn to call external APIs "
            "in a self-supervised manner. Toolformer learns which tools to call, when to call them, "
            "and how to incorporate results into the output."
        ),
        "metadata": {"year": 2023, "topic": "tools", "authors": "Schick et al."},
    },
    {
        "id": "doc_010",
        "title": "Generative Agents: Interactive Simulacra of Human Behavior",
        "text": (
            "Park et al. (2023) created generative agents backed by LLMs that simulate "
            "believable human behavior. Each agent has a memory stream, retrieval mechanism, "
            "and reflection layer. This work shows episodic memory and reflection as critical "
            "agent capabilities."
        ),
        "metadata": {"year": 2023, "topic": "memory", "authors": "Park et al."},
    },
]