# AI Visa & Travel Document Assistant

An intelligent assistant that helps users navigate visa requirements, travel document regulations, and embassy processes using a Retrieval-Augmented Generation (RAG) pipeline powered by LangChain and OpenAI-compatible LLMs.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Docker Host                                  │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    Frontend (Nginx)                          │   │
│  │              React · TypeScript · TailwindCSS                │   │
│  │                                                              │   │
│  │  /assets/* ──▶ static files (hashed, 1-year cache)          │   │
│  │  /api/*    ──▶ reverse proxy ──┐                            │   │
│  │  /*        ──▶ SPA fallback    │                            │   │
│  └────────────────────────────────│────────────────────────────┘   │
│                                 :80                                 │
│                                   │                                 │
│                                   ▼                                 │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    Backend (Uvicorn)                         │   │
│  │                FastAPI · LangChain · Python 3.11             │   │
│  │                                                              │   │
│  │  ┌──────────┐   ┌───────────────┐   ┌──────────────────┐   │   │
│  │  │ REST API │──▶│ Agent + Tools │──▶│ RAG Pipeline     │   │   │
│  │  │ Routes   │   │ (LangGraph)   │   │ Retriever+Chain  │   │   │
│  │  └──────────┘   └───────────────┘   └────────┬─────────┘   │   │
│  │                                               │             │   │
│  │  ┌──────────────────────────────────────────┐ │             │   │
│  │  │ In-Memory Stores                         │ │             │   │
│  │  │ Chat Sessions · Documents · Applications │ │             │   │
│  │  └──────────────────────────────────────────┘ │             │   │
│  └───────────────────────────────────────────────│─────────────┘   │
│                                                  │                 │
│  ┌───────────────────────────────────────────────▼─────────────┐   │
│  │              ChromaDB (Persistent Volume)                   │   │
│  │         Vector embeddings for RAG retrieval                 │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  data/ (Read-only mount)                                    │   │
│  │  Visa requirements, embassy procedures, application guides  │   │
│  └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

## Project Structure

```
visa-assistant/
├── docker-compose.yml          # Production orchestration
├── .env.example                # Environment variable template
│
├── frontend/                   # React SPA
│   ├── Dockerfile              # Multi-stage: Node build → Nginx serve
│   ├── nginx.conf              # SPA routing + API reverse proxy
│   ├── src/
│   │   ├── components/         # Reusable UI (ChatMessage, ChecklistItem, etc.)
│   │   ├── pages/              # Route-level views (Home, Chat, Documents, etc.)
│   │   ├── services/           # Axios API client
│   │   ├── hooks/              # useChat, useChecklist
│   │   └── types/              # TypeScript interfaces
│   ├── vitest.config.ts        # Test configuration
│   └── package.json
│
├── backend/                    # Python API server
│   ├── Dockerfile              # Python 3.11-slim + Uvicorn
│   ├── app/
│   │   ├── main.py             # FastAPI entrypoint
│   │   ├── api/                # Route handlers (chat, visa, documents, checklist)
│   │   ├── agents/             # LangChain agent + fallback router
│   │   ├── rag/                # Retriever, vector store, document loader, chains
│   │   ├── models/             # Pydantic schemas
│   │   ├── services/           # Business logic (checklist, document analyzer, etc.)
│   │   └── utils/              # Config, errors, helpers
│   ├── ingest.py               # CLI ingestion pipeline
│   └── requirements.txt
│
├── data/                       # Source documents (RAG knowledge base)
│   ├── usa_tourist/
│   ├── uk_visitor/
│   ├── canada_visitor/
│   ├── schengen/
│   └── australia_visitor/
│
├── vectorstore/                # ChromaDB persistence (Docker volume mount)
└── docs/
```

## Key Technologies

| Layer     | Stack                                                         |
|-----------|---------------------------------------------------------------|
| Frontend  | Vite, React 18, TypeScript, TailwindCSS, React Router, Axios |
| Backend   | Python 3.11+, FastAPI, Uvicorn                                |
| AI/ML     | LangChain, LangGraph, OpenAI-compatible API                   |
| RAG       | ChromaDB (vector store), Document loaders, Retriever chains   |
| Deploy    | Docker, Nginx, docker-compose                                 |

## Installation

### Prerequisites

- **Docker & Docker Compose** (recommended), or
- **Python 3.11+** and **Node.js 20+** for local development

### Quick Start with Docker

```bash
# 1. Clone and configure
git clone <repo-url> && cd visa-assistant
cp .env.example .env

# 2. Edit .env — set your OpenAI API key (optional, works without it in fallback mode)
nano .env

# 3. Build and start
docker compose up -d --build

# 4. Ingest visa documents into the vector store (first time only)
docker compose run --rm ingest

# 5. Open http://localhost
```

### Local Development

#### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp ../.env.example .env
# Edit .env — set OPENAI_API_KEY (optional)

# Ingest data (first time)
python ingest.py

# Start server
uvicorn app.main:app --reload
# → http://localhost:8000
# → http://localhost:8000/docs (Swagger UI)
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## Environment Variables

| Variable             | Default                          | Description                                      |
|----------------------|----------------------------------|--------------------------------------------------|
| `OPENAI_API_KEY`     | *(empty)*                        | API key for LLM. Leave empty for fallback mode.  |
| `OPENAI_BASE_URL`    | `https://api.openai.com/v1`     | Custom endpoint (Azure, Ollama, etc.)             |
| `OPENAI_MODEL`       | `gpt-4o-mini`                   | Model for RAG generation + agent                  |
| `CHROMA_PERSIST_DIR` | `vectorstore`                   | ChromaDB persistence directory                    |
| `JWT_SECRET`         | *(embedded dev fallback)*        | Secret key for JWT token signing                  |
| `APP_NAME`           | `Visa Assistant API`            | Application display name                          |
| `DEBUG`              | `false`                         | Enable debug mode                                |
| `CORS_ORIGINS`       | `http://localhost:5173`         | Comma-separated allowed origins                   |
| `VITE_API_BASE_URL`  | `/api`                          | Frontend API base URL (set in `frontend/.env`)    |

> **Fallback mode** (no `OPENAI_API_KEY`): The system uses rule-based tool routing and SHA256 hash embeddings. Checklist generation and visa search work fully; chat responses use pre-written context snippets instead of LLM generation.

## Deployment

### Production Build

```bash
# Full production deployment
docker compose up -d --build
```

This starts:

| Service    | Port | Description                    |
|------------|------|--------------------------------|
| `frontend` | 80   | Nginx serving the React SPA    |
| `backend`  | 8000 | FastAPI + Uvicorn              |

### Data Ingestion

The vector store must be populated before the backend can retrieve visa documents:

```bash
# Run ingestion (data/ → ChromaDB)
docker compose run --rm ingest

# Re-ingest with fresh data
docker compose run --rm ingest python ingest.py --data-dir /app/data --recreate
```

### Persistent Storage

| Volume         | Container Path         | Description                |
|----------------|------------------------|----------------------------|
| `vectorstore`  | `/app/vectorstore`     | ChromaDB embeddings + index |
| `data` bind    | `/app/data` (read-only)| Source visa documents       |

### Common Operations

```bash
# View logs
docker compose logs -f backend
docker compose logs -f frontend

# Stop all services
docker compose down

# Stop and remove volumes (fresh start)
docker compose down -v

# Rebuild a single service
docker compose build backend
docker compose up -d backend
```

### Health Check

```bash
curl http://localhost:8000/api/health
# {"status":"ok","app":"Visa Assistant API"}
```

## API Endpoints

| Method   | Path                                          | Description                    |
|----------|-----------------------------------------------|--------------------------------|
| `GET`    | `/api/health`                                 | Health check                   |
| `POST`   | `/api/chat`                                   | Send chat message              |
| `GET`    | `/api/chat/sessions`                          | List chat sessions             |
| `POST`   | `/api/chat/sessions`                          | Create chat session            |
| `GET`    | `/api/chat/sessions/{id}`                     | Get session with history       |
| `POST`   | `/api/generate-checklist`                     | Generate visa checklist        |
| `GET`    | `/api/documents/checklist`                    | Get document checklist         |
| `POST`   | `/api/documents/upload`                       | Upload document                |
| `POST`   | `/api/documents/analyze`                      | Analyze document content       |
| `PATCH`  | `/api/documents/{id}/complete`                | Mark document complete         |
| `GET`    | `/api/visa/countries`                         | List supported countries       |
| `GET`    | `/api/visa/countries/{code}/types`            | List visa types for country    |
| `GET`    | `/api/visa/countries/{code}/types/{id}/reqs`  | Get visa requirements          |
| `GET`    | `/api/applications`                           | List visa applications         |
| `POST`   | `/api/applications`                           | Create application             |
| `PATCH`  | `/api/applications/{id}/status`               | Update application status      |

## Troubleshooting

### Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `ModuleNotFoundError: No module named 'jq'` | Missing JSON query library for document loading | `pip install jq` |
| `ModuleNotFoundError: No module named 'langgraph'` | Missing LangGraph agent library | `pip install langgraph>=0.4.0` |
| Frontend returns `422 Validation Error` on chat | Frontend sends `sessionId` (camelCase) instead of `session_id` | Ensure `api.ts` sends `session_id` in the request body |
| `ImportError: cannot import name 'OllamaEmbeddings'` | Deprecated import path from `langchain-community` | Install `langchain-ollama` and update import to `from langchain_ollama import OllamaEmbeddings` |
| ChromaDB fails to persist | Directory not writable or path is incorrect | Set `CHROMA_PERSIST_DIR` to an absolute path |
| Vector store is empty | Documents were never ingested | Run `python ingest.py` (or `docker compose run --rm ingest`) |

### Deprecation Warnings (not errors)

- **`langchain-community` is being sunset** — The project works fine but consider migrating integration packages to standalone ones (e.g., `langchain-openai`, `langchain-chroma`, `langchain-ollama`).
- **`OllamaEmbeddings` moved to `langchain-ollama`** — Works for now; update the import when `langchain-community` drops support.
- **`asyncio.iscoroutinefunction` deprecated in Python 3.16** — Upstream ChromaDB issue; not affecting functionality.

## Testing

### Backend (pytest)

```bash
cd backend
pip install -r requirements-test.txt
pytest tests/ -v
```

### Frontend (vitest)

```bash
cd frontend
npm install
npx vitest run
```

## License

MIT
