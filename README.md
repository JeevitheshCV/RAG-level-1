# RAG Level 1

A practical Retrieval-Augmented Generation (RAG) system built from scratch using Python.

This project implements the complete RAG pipeline in a transparent way so each stage can be understood, tested, and improved independently.

## Architecture

```text
PDF
 ↓
Document Parsing
 ↓
Structured Blocks
 ↓
Structure-Aware Chunking
 ↓
Embeddings
 ↓
Vector Database
 ↓
Semantic Retrieval
 ↓
Prompt Construction
 ↓
Local LLM
 ↓
Grounded Answer
```

## Tech Stack

- Python 3.11
- Docling
- BAAI/bge-m3
- Sentence Transformers
- Qdrant
- Ollama
- Qwen3

## Project Structure

```text
RAG-level-1/
│
├── data/
│   └── .gitkeep
│
├── src/
│   ├── __init__.py
│   ├── loader.py
│   ├── block_extractor.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── prompt.py
│   └── generator.py
│
├── ingest.py
├── chat.py
├── requirements.txt
├── README.md
└── .gitignore
```

## How It Works

### 1. PDF Parsing

`src/loader.py` uses Docling to parse PDF documents while preserving document structure.

```text
PDF
 ↓
DoclingDocument
```

Docling extracts information such as:

- paragraphs
- section headings
- lists
- tables
- page provenance

---

### 2. Block Extraction

`src/block_extractor.py` converts Docling-specific objects into a normalized internal structure.

Example:

```python
{
    "block_id": 42,
    "block_type": "paragraph",
    "text": "...",
    "page_start": 7,
    "page_end": 7,
    "heading_path": [
        "4.1 Understanding the organization and its context"
    ]
}
```

The block extraction stage also handles:

- text normalization
- basic noise filtering
- document furniture filtering
- table conversion
- page tracking

---

### 3. Structure-Aware Chunking

`src/chunker.py` converts document blocks into retrieval chunks.

The chunker:

- preserves section boundaries
- groups neighboring blocks
- uses the BGE-M3 tokenizer for token counting
- targets approximately 512 tokens
- enforces a maximum chunk size of 768 tokens
- splits oversized prose using sentence boundaries
- splits oversized tables using row boundaries
- uses token-level splitting only as a fallback

Example chunk:

```python
{
    "chunk_id": 18,
    "text": "...",
    "heading_path": [
        "5.1 Leadership and commitment"
    ],
    "page_start": 8,
    "page_end": 8,
    "source_block_ids": [
        64,
        65,
        66
    ],
    "token_count": 206
}
```

---

### 4. Embeddings

`src/embeddings.py` generates dense embeddings using:

```text
BAAI/bge-m3
```

The dense embedding dimension is:

```text
1024
```

The embeddings are normalized before being stored.

---

### 5. Vector Storage

`src/vector_store.py` uses Qdrant as the vector database.

Each stored Qdrant point contains:

```text
ID
+
1024-dimensional vector
+
payload
```

The payload includes:

```python
{
    "text": "...",
    "heading_path": [...],
    "page_start": 8,
    "page_end": 8,
    "source_block_ids": [...],
    "token_count": 206
}
```

Local Qdrant storage is created inside:

```text
qdrant_storage/
```

This folder is excluded from Git.

---

### 6. Retrieval

`src/retriever.py` converts a user question into a BGE-M3 embedding and searches Qdrant for the most semantically similar chunks.

```text
Question
 ↓
BGE-M3
 ↓
Query Vector
 ↓
Qdrant
 ↓
Top-K Relevant Chunks
```

Example query:

```text
What should an organization consider when determining the scope of its ISMS?
```

Example retrieval result:

```text
Rank: 1
Score: 0.7025
Section: 4.3 Determining the scope of the information security management system
```

---

### 7. Prompt Construction

`src/prompt.py` combines:

```text
User Question
+
Retrieved Context
+
Grounding Instructions
```

The prompt instructs the LLM to answer only from the retrieved document content.

---

### 8. Local LLM Generation

`src/generator.py` uses Ollama to run a local LLM.

Current model:

```text
qwen3:4b
```

The final RAG query flow is:

```text
Question
 ↓
BGE-M3 Query Embedding
 ↓
Qdrant Retrieval
 ↓
Top-K Chunks
 ↓
Prompt Builder
 ↓
Qwen3 via Ollama
 ↓
Grounded Answer
```

## Setup

### Clone the Repository

```bash
git clone https://github.com/JeevitheshCV/RAG-level-1.git
cd RAG-level-1
```

### Create a Virtual Environment

Python 3.11 is recommended.

On Windows:

```powershell
py -3.11 -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Add a PDF

PDF files are intentionally excluded from Git.

Place a PDF inside the `data/` directory.

Example:

```text
data/sample.pdf
```

The repository contains:

```text
data/.gitkeep
```

This keeps the `data/` directory in Git even though PDF files are ignored.

## Run Ingestion

Make sure `ingest.py` points to the correct PDF path.

Then run:

```bash
python ingest.py
```

The ingestion pipeline performs:

```text
PDF
 ↓
Docling Parsing
 ↓
Block Extraction
 ↓
Chunking
 ↓
BGE-M3 Embeddings
 ↓
Qdrant Storage
```

Example output:

```text
Document parsed.
Blocks extracted: 311
Chunks created: 55

Generating embeddings...

Embedding dimension: 1024
Embeddings created: 55

Creating Qdrant collection...
Storing chunks in Qdrant...

Ingestion complete.
```

## Install Ollama

Install Ollama separately on your machine.

After installation, verify:

```bash
ollama --version
```

Download the Qwen3 model:

```bash
ollama pull qwen3:4b
```

Verify the model:

```bash
ollama list
```

## Run the RAG Chat

After ingestion is complete and Ollama is available:

```bash
python chat.py
```

Example question:

```text
What should an organization consider when determining the scope of its ISMS?
```

The system will:

```text
Question
 ↓
Create Query Embedding
 ↓
Search Qdrant
 ↓
Retrieve Relevant Chunks
 ↓
Build Prompt
 ↓
Generate Answer with Qwen3
```

## Current Status

Implemented:

- [x] PDF parsing
- [x] document structure extraction
- [x] paragraph extraction
- [x] list extraction
- [x] table extraction
- [x] text normalization
- [x] structure-aware chunking
- [x] token-aware chunk sizing
- [x] oversized block splitting
- [x] BGE-M3 dense embeddings
- [x] local Qdrant vector storage
- [x] semantic retrieval
- [x] page provenance
- [x] source metadata
- [x] prompt construction
- [x] local LLM integration structure

Planned improvements:

- [ ] retrieval score thresholds
- [ ] hybrid dense + sparse retrieval
- [ ] reranking
- [ ] multi-document ingestion
- [ ] document IDs and metadata filtering
- [ ] automated RAG evaluation
- [ ] FastAPI service
- [ ] web chat interface
- [ ] Docker deployment
- [ ] observability and tracing

## Why This Project Exists

Many RAG examples hide important behavior behind large frameworks.

This project keeps the main components separate:

```text
Parsing
Chunking
Embedding
Storage
Retrieval
Prompting
Generation
```

This makes it easier to understand how RAG works and progressively improve the system toward a production-grade architecture.

## Notes

The following are intentionally not committed to Git:

```text
.venv/
qdrant_storage/
data/*.pdf
.env
```

PDF documents may be copyrighted or private, so they remain local.

The empty file:

```text
data/.gitkeep
```

is intentional. Git does not track empty directories, so `.gitkeep` ensures the `data/` directory exists after cloning the repository.

## License

This repository contains source code for educational and development purposes.

Documents placed inside the `data/` directory are not included in the repository and remain subject to their original copyright or licensing terms.