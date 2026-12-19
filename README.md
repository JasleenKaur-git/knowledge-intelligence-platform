# Organisational Knowledge Intelligence Platform

An AI-powered document intelligence platform that combines **Retrieval-Augmented Generation (RAG)** and **GraphRAG** to help users search, retrieve, and understand information across collections of documents.

## Overview

Traditional RAG systems primarily retrieve information based on semantic similarity. However, relevant information may also exist in documents connected through hyperlinks, references, or other relationships.

This project explores how graph-based retrieval can complement traditional vector search to improve knowledge discovery across interconnected documents.

## Planned Features

- Upload and organise document collections.
- Extract text, metadata, hyperlinks, and references.
- Process documents into searchable chunks.
- Retrieve information using Standard RAG.
- Retrieve connected information using GraphRAG.
- Generate answers grounded in retrieved evidence.
- Display source citations and retrieved passages.
- Compare retrieval strategies and evaluate their performance.

## Planned Technology Stack

- **Language:** Python
- **Frontend:** Streamlit
- **Database:** Supabase (PostgreSQL and pgvector)
- **Retrieval:** Vector search and graph traversal
- **Embeddings:** To be finalised
- **LLM:** To be finalised

## Development Status

<text>Currently in the initial setup phase. Architecture, ingestion, retrieval, evaluation, and interface will be implemented incrementally.</text>

## Project Goals

- Compare traditional RAG and GraphRAG.
- Improve retrieval across interconnected documents.
- Provide transparent, evidence-grounded answers.
- Evaluate retrieval quality, latency, and answer reliability.
- Build a practical document intelligence application.

---

*This project is under active development.*