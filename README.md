# Sanad RAG — Django REST

Arabic question answering over a shared corpus of local company policies. Django owns users, documents, chunks, query history, and 384-dimensional vectors in one PostgreSQL schema. Retrieval combines cosine similarity with Sanad's Arabic lexical gate; answers come from NVIDIA, Ollama, or a source excerpt.

## Stack

- Django 5, Django REST Framework, SimpleJWT
- PostgreSQL with the `pgvector` extension and an HNSW cosine index
- `intfloat/multilingual-e5-small` through `sentence-transformers`
- React 18, TypeScript, Vite, Tailwind CSS 4, Arabic RTL

## Local setup

### 1. PostgreSQL

The included Compose file starts PostgreSQL 16 with pgvector:

```powershell
docker compose up -d db
Copy-Item .env.example .env
```

Alternatively, install PostgreSQL/pgvector yourself and set `DATABASE_URL` in `.env`. The migration creates the extension, so the database user needs permission to run `CREATE EXTENSION vector`.

### 2. Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
cd backend
python manage.py migrate
# Option A: interactive
python manage.py createsuperuser
# Option B: seed default admin (email: admin@sanad.local, password: admin12345)
python manage.py seed_admin
python manage.py runserver 8000
```

The superuser receives the `admin` role. There is no public signup; administrators create other accounts through the UI or `/api/users/`.

**Default admin (via `seed_admin`):**
- Email: `admin@sanad.local`
- Password: `admin12345`
- Role: `admin` (also `is_staff`, `is_superuser`)

Override with `--email` / `--password`; use `--force` to reset password if the account already exists.

The embedding model is **not loaded at startup**. The first upload, reindex, evaluation, or ask request downloads/loads it and subsequent requests reuse the same process-wide instance. Embeddings use normalized `query: ` and `passage: ` E5 inputs.

### 3. Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:4317`. Vite proxies `/api` to Django on port 8000.

### 4. Index the Arabic policies

Log in as an editor/admin and use **إعادة الفهرسة**, or call `POST /api/documents/reindex/` with an empty JSON body. The default operation reads all `.md`/`.txt` files under `data/docs` and all uploaded documents stored in PostgreSQL. To reindex only selected files:

```json
{"files": ["اجازات-سنوية.md", "ساعات-العمل.md"]}
```

Chunking splits on words with length 70 and overlap 12. Chunks are batch-encoded and bulk-created; each document's chunks are replaced in one transaction. An unchanged SHA-256 content hash skips embedding.

## LLM configuration

Set `SANAD_LLM_PROVIDER` to `retrieval_only`, `ollama`, or `nvidia`. With no valid explicit provider, Sanad selects NVIDIA when `LLM_API_KEY` is present and otherwise uses retrieval-only mode.

| Provider | Environment |
| --- | --- |
| `retrieval_only` | None; returns the best chunk (at most 600 characters) |
| `ollama` | `OLLAMA_URL` (default `http://127.0.0.1:11434`), `OLLAMA_MODEL` (default `qwen2.5:3b`) |
| `nvidia` | `LLM_API_KEY`, `LLM_API_BASE`, `LLM_MODEL` |

NVIDIA defaults to `https://integrate.api.nvidia.com/v1` and `nvidia/nemotron-3.5-lightning-30b-a3b`. Network/provider failures fall back to the excerpt. Responses include `المصدر: <filename>`.

## Management commands

| Command | Description |
| --- | --- |
| `python manage.py seed_admin` | Create default admin (email `admin@sanad.local`, password `admin12345`) |
| `python manage.py seed_admin --email me@company.com --password secret --force` | Create or update admin with custom credentials |
| `python manage.py evaluate` | Run retrieval evaluation against `eval/questions.json` |
| `python manage.py evaluate --output ../eval/report.json --fail-on-error` | Write JSON report, exit non-zero on failures |

## API

Authentication uses `POST /api/auth/token/` with `email` and `password`, and `POST /api/auth/token/refresh/`. Access tokens last 15 minutes; refresh tokens rotate and previous tokens are blacklisted.

| Endpoint | Methods | Access |
| --- | --- | --- |
| `/api/health/` | GET | Public |
| `/api/auth/token/`, `/api/auth/token/refresh/` | POST | Public credentials/token |
| `/api/auth/me/` | GET | Authenticated |
| `/api/ask/` | POST | Reader and above |
| `/api/queries/` | GET | Caller's paginated history |
| `/api/documents/` | GET | Reader and above |
| `/api/documents/` | POST | Editor and above; multipart `file`, optional `title` |
| `/api/documents/{id}/` | DELETE | Editor and above |
| `/api/documents/reindex/` | POST | Editor and above |
| `/api/users/` | GET, POST | Admin |
| `/api/users/{id}/` | PATCH | Admin |

Lists use a page size of 20. The corpus is shared: document search is never filtered by uploader. `POST /api/ask/` returns 503 for an empty index and 404 with Sanad's Arabic no-match message when the score or lexical gate fails. The minimum score is `SANAD_MIN_RETRIEVAL_SCORE` (default `0.45`).

## Evaluation

After indexing:

```powershell
cd backend
python manage.py evaluate
python manage.py evaluate --output ..\eval\report.json --fail-on-error
```

The command uses the original 25-question set in `eval/questions.json` and reports expected/source filenames, excerpt checks, and accuracy.

## Tests and checks

Tests require PostgreSQL/pgvector. `TEST_DATABASE_URL` is preferred during tests; otherwise Django derives a test database from `DATABASE_URL`.

```powershell
pytest -q
cd backend
python manage.py check
python manage.py makemigrations --check
cd ..\frontend
npm run build
```

The suite covers token login, inactive users, the reader/editor/admin role matrix, pure Arabic lexical/chunking functions, empty-index 503, gated 404, and successful source attribution with a mocked embedder. It does not download the embedding model.
