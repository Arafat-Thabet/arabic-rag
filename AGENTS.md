# Agent Rules for arabic-rag

## Project Overview

This is an **Arabic RAG (Retrieval-Augmented Generation)** application with:
- **Backend**: Django 5.x + Django REST Framework (Python 3.11+)
- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS
- **Architecture**: Modular Django apps (`accounts`, `documents`, `qa`)

---

## Backend Rules (Django)

### Code Style
- Follow **PEP 8** and **Django coding style**
- Use **type hints** everywhere (enable `mypy` strict mode)
- Prefer **class-based views** (CBVs) over function-based views
- Use **Django REST Framework** serializers for all API endpoints

### Project Structure
```
backend/
├── apps/
│   ├── accounts/     # User authentication & profiles
│   ├── documents/    # Document upload, processing, embeddings
│   └── qa/           # Question-answering, RAG pipeline
├── config/           # Django settings, URLs, WSGI
└── tests/            # Test suite
```

### Key Patterns
- **Models**: Define in `apps/<app>/models.py`, use `AbstractBaseUser` for custom user model
- **Views**: Use DRF `ViewSet` + `Router` for REST APIs
- **Serializers**: Separate read/write serializers when fields differ
- **Permissions**: Use custom permission classes in `apps/<app>/permissions.py`
- **Services**: Business logic in `apps/<app>/services.py` (not in views)
- **Tasks**: Async work (embedding, indexing) via Celery in `apps/<app>/tasks.py`

### Database
- Use **PostgreSQL** in production, SQLite for local dev
- Run migrations: `python manage.py makemigrations && python manage.py migrate`
- Never edit migration files after committing

### Testing
- Tests in `backend/tests/` mirroring app structure
- Use `pytest-django` with `factory_boy` for fixtures
- Run: `cd backend && pytest -v`

---

## Frontend Rules (React + TypeScript)

### Code Style
- **TypeScript strict mode** enabled — no `any`, use proper types
- **ESLint + Prettier** configured — run `npm run lint` before commit
- **Function components** with hooks only (no class components)
- **Path aliases**: `@/*` maps to `src/*`

### Project Structure
```
frontend/src/
├── auth/           # Auth context, hooks, API
├── components/     # Reusable UI components
│   ├── ui/         # Primitive components (Button, Input, etc.)
│   └── features/   # Feature-specific components
├── lib/            # Utilities, API clients, helpers
├── types/          # Shared TypeScript interfaces
└── pages/          # Page-level components (if using router)
```

### Key Patterns
- **API layer**: Centralized in `src/lib/api.ts` using `fetch` or `axios`
- **State**: React Context for auth/theme, TanStack Query for server state
- **Forms**: React Hook Form + Zod validation
- **Styling**: Tailwind CSS v4 — use design tokens from `tailwind.config.js`
- **Components**: Compose from primitives in `components/ui/`

### Testing
- Unit tests: Vitest + React Testing Library
- E2E: Playwright (if configured)
- Run: `cd frontend && npm run test`

---

## Shared Conventions

### Git & Commits
- **Conventional Commits**: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`
- Branch naming: `feature/<short-desc>`, `fix/<short-desc>`, `chore/<short-desc>`
- PRs require: passing tests, lint, type-check

### Environment
- Copy `.env.example` → `.env` for local dev
- Never commit secrets — use `.env.local` for machine-specific values

### Arabic-Specific
- RTL support: Tailwind `rtl:` variants, CSS `dir="rtl"` on `<html>`
- Font: Use Arabic-friendly font (configured in Tailwind)
- Text handling: Normalize Arabic text (tatweel, diacritics) in backend services

---

## Common Commands

| Task | Command |
|------|---------|
| Backend dev server | `cd backend && python manage.py runserver` |
| Frontend dev server | `cd frontend && npm run dev` |
| Backend tests | `cd backend && pytest` |
| Frontend tests | `cd frontend && npm run test` |
| Lint frontend | `cd frontend && npm run lint` |
| Type-check frontend | `cd frontend && npm run typecheck` |
| Django migrations | `cd backend && python manage.py makemigrations && python manage.py migrate` |
| Collect static | `cd backend && python manage.py collectstatic` |

---

## What to Avoid

- ❌ Direct model imports in views — use services
- ❌ Business logic in serializers — keep validation only
- ❌ `any` types in TypeScript
- ❌ Inline styles — use Tailwind classes
- ❌ Hardcoded API URLs — use centralized API client
- ❌ Committing `.env` or `*.pyc` or `node_modules`
- ❌ Skipping migrations for model changes

---

## Useful References

- Django: `backend/config/settings.py` for config
- DRF: `backend/apps/*/serializers.py`, `views.py`
- React: `frontend/src/lib/api.ts`, `frontend/src/auth/`
- Tailwind: `frontend/tailwind.config.js`, `frontend/src/index.css`