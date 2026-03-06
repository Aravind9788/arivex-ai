# Arivex - RAG Chatbot

**Intelligence Built Around Your Business and Study**

A multi-document RAG (Retrieval-Augmented Generation) chatbot that lets you upload files and ask questions to get accurate, context-based answers powered by AI.

## Features

- **Multi-format upload** — PDF, DOCX, TXT, CSV, Excel, Images (OCR)
- **Accurate Q&A** — Answers strictly from your uploaded content
- **Multi-file support** — Upload many documents and query across all of them
- **File management** — View and delete uploaded documents
- **Source attribution** — See which files the answer came from

## Tech Stack

- **Backend:** FastAPI, FAISS, Sentence Transformers, SQLite
- **LLM:** Ollama (Mistral)
- **Frontend:** HTML, CSS, JavaScript
- **Embedding Model:** BAAI/bge-base-en-v1.5

## Setup

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Make sure Ollama is running with Mistral
ollama run mistral

# 4. Start the server
uvicorn app.main:app --reload
```

Open **http://localhost:8000** in your browser.

## Project Structure

```
rag_chatbot/
├── app/
│   ├── api/
│   │   ├── upload.py      # File upload & indexing
│   │   ├── chat.py        # Question answering
│   │   └── files.py       # File management
│   ├── services/
│   │   ├── file_processor.py  # Text extraction
│   │   ├── chunker.py        # Text chunking
│   │   ├── embedder.py       # Embedding generation
│   │   ├── retriever.py      # Similarity search
│   │   ├── llm_engine.py     # Ollama integration
│   │   └── vector_store.py   # FAISS index management
│   ├── database/
│   │   └── db.py          # SQLite setup
│   └── main.py            # FastAPI app
├── web/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── requirements.txt
└── .gitignore
```

## License

MIT
