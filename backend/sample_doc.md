# Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation is a technique that combines an information
retrieval system with a large language model. Instead of relying solely on
the model's parametric memory, RAG retrieves relevant documents from an
external knowledge base and provides them as context to the generator.

## Architecture

A typical RAG system has two main components:

1. **Retriever**: Given a query, finds the most relevant documents or passages
   from a corpus. Common approaches include dense retrieval (embeddings) and
   sparse retrieval (BM25).

2. **Generator**: A language model that takes the retrieved context and
   produces a coherent answer. The generator conditions on both the query
   and the retrieved passages.

## Benefits

RAG reduces hallucination because the model can ground its answers in
retrieved evidence. It also allows knowledge to be updated without
retraining the model, simply by updating the underlying document store.

## Challenges

Retrieval quality is critical. If the retriever returns irrelevant passages,
the generator may produce incorrect answers. Chunking strategy, embedding
model choice, and reranking all affect end-to-end quality.