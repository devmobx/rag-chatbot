# RAG Chatbot

Upload PDF documents and ask questions about them. Built with FastAPI, pgvector, Google Gemini (embeddings), and Groq (LLM).

## Stack

- **API** — FastAPI + uvicorn
- **Embeddings** — Google Gemini (`gemini-embedding-2`)
- **LLM** — Groq
- **Database** — PostgreSQL 16 + pgvector
- **Package manager** — conda/mamba

## Prerequisites

- [Docker](https://www.docker.com/)
- [Miniforge](https://github.com/conda-forge/miniforge) (conda/mamba)
- A [Google AI Studio](https://aistudio.google.com/) API key
- A [Groq](https://console.groq.com/) API key

## Setup

### 1. Clone the repo

```bash
git clone <repo-url>
cd rag-chatbot
```

### 2. Create the conda environment

```bash
mamba env create -f environment.yml
mamba activate rag-chatbot
```

### 3. Configure environment variables

Copy the example and fill in your keys:

```bash
cp .env.example .env
```

```env
GEMINI_API_KEY=your_gemini_api_key
EMBEDDING_MODEL=gemini-embedding-2
GROQ_API_KEY=your_groq_api_key
LARGE_LANGUAGE_MODEL=openai/gpt-oss-20b
POSTGRES_USER=rag_chatbot_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=rag_chatbot_db
DATABASE_URL=postgresql://rag_chatbot_user:your_password@localhost:5432/rag_chatbot_db
DATABASE_POOL_MIN=2
DATABASE_POOL_MAX=10
```

### 4. Start the database

```bash
docker compose up -d
```

### 5. Start the API

```bash
uvicorn app.main:app --reload
```

The API and UI are both served at `http://localhost:8000`.

## Usage

### UI

Open `http://localhost:8000` in your browser. Upload a PDF, then ask questions about it.

### API

#### Ingest a PDF

```bash
curl http://localhost:8000/ingest -F "file=@/path/to/document.pdf"
```

#### Ask a question

```bash
curl http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?"}'
```

#### Check health

```bash
curl http://localhost:8000/health
```

### Swagger docs

`http://localhost:8000/docs`

## Project structure

```text
app/
├── core/
│   ├── config.py         # Settings (pydantic-settings)
│   ├── database.py       # Connection pool + table init
│   ├── dependencies.py   # FastAPI dependency aliases
│   ├── embeddings.py     # Gemini embedding + Groq generation
│   └── exceptions.py     # Domain exceptions + handlers
├── health/
│   ├── router.py         # GET /health
│   └── schemas.py
├── ingest/
│   ├── router.py         # POST /ingest
│   ├── schemas.py
│   └── service.py        # PDF parsing + ingestion pipeline
├── query/
│   ├── router.py         # POST /query
│   ├── schemas.py
│   └── service.py        # Similarity search + answer generation
└── main.py
static/
└── index.html            # Browser UI
```
