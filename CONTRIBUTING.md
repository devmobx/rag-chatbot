# Contributing

## Prerequisites

- [Docker](https://www.docker.com/)
- [Miniforge](https://github.com/conda-forge/miniforge)

## Local setup

**1. Clone and enter the repo**

```bash
git clone <repo-url>
cd rag-chatbot
```

**2. Create the environment**

```bash
mamba env create -f environment.yml
mamba activate rag-chatbot
```

**3. Configure environment variables**

```bash
cp .env.example .env
```

Fill in your Gemini and Groq API keys. The database values can stay as-is for local development.

**4. Start the database**

```bash
docker compose up -d
```

**5. Start the API**

```bash
uvicorn app.main:app --reload
```

The API is now running at `http://localhost:8000`. Open `http://localhost:8000/health` to verify the database connection is up.

## Running tests

```bash
pytest -v
```

Tests use mocked external services — no real API keys are needed to run them.

## Project structure

```text
app/
├── core/           # Shared config, dependencies, embeddings, exceptions
├── health/         # GET /health
├── ingest/         # POST /ingest — PDF upload and ingestion pipeline
└── query/          # POST /query — similarity search and answer generation
```

Each feature folder contains `router.py`, `service.py`, and `schemas.py`. Business logic lives in `service.py`. HTTP concerns stay in `router.py`. Shared Pydantic models go in `schemas.py`.

## Commit messages

This project follows [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add PDF ingestion endpoint
fix: return 429 when embedding quota is exceeded
refactor: extract chunk logic into utils
```

## Submitting a PR

1. Fork the repo and create a branch from `main`
2. Make your changes
3. Run `pytest -v` and confirm all tests pass
4. Open a pull request with a clear description of what changed and why
