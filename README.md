# SDLC AI Orchestrator

An AI-powered SaaS platform that transforms client requirements into complete software delivery artifacts across the Software Development Life Cycle (SDLC).

## Workflow Pipeline

```
Client Requirement → Requirement Analysis → BRD → PRD → User Stories → Developer Prompts → QA Test Cases
```

Every artifact maintains full traceability from requirement to test case.

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python 3.12+, FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis, Celery |
| Frontend | Angular 20, Angular Material, RxJS |
| AI | OpenAI, Anthropic, Gemini |
| DevOps | Docker, Docker Compose, GitHub Actions |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.12+ (for local backend development)

### 1. Clone and configure

```bash
cp .env.example .env
# Edit .env with your API keys and secrets
```

### 2. Start with Docker Compose

```bash
docker compose up -d
```

Services:
- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### 3. Local development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm start
```

**Celery worker:**
```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API endpoints
│   │   ├── core/            # Config, security, permissions
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic & AI engine
│   │   └── workers/         # Celery async tasks
│   ├── alembic/             # Database migrations
│   └── tests/               # Pytest suite
├── frontend/
│   └── src/app/
│       ├── core/            # Auth, guards, interceptors
│       ├── features/        # Page components
│       ├── layout/          # Shell layout
│       └── shared/          # Reusable components
├── docs/                    # Architecture & deployment guides
├── docker-compose.yml
└── .github/workflows/       # CI/CD pipeline
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Email login (JWT) |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| GET | `/api/v1/auth/me` | Current user profile |

### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/projects` | Create project |
| GET | `/api/v1/projects` | List/search projects |
| GET | `/api/v1/projects/{id}` | Get project |
| PUT | `/api/v1/projects/{id}` | Update project |
| DELETE | `/api/v1/projects/{id}` | Delete project |
| POST | `/api/v1/projects/{id}/archive` | Archive project |

### Workflow
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/generate/brd` | Generate BRD |
| POST | `/api/v1/generate/prd` | Generate PRD |
| POST | `/api/v1/generate/userstories` | Generate user stories |
| POST | `/api/v1/generate/devprompt` | Generate dev prompts |
| POST | `/api/v1/generate/testcases` | Generate QA test cases |

### Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/export/pdf` | Export document as PDF |
| POST | `/api/v1/export/docx` | Export document as DOCX |

## RBAC Roles

| Role | Permissions |
|------|------------|
| Admin | Full access |
| Manager | Projects, requirements, workflow, audit |
| Business Analyst | Projects, requirements, workflow, export |
| Developer | Read projects, documents, export |
| QA | Read + test case generation |

## Security Features

- JWT authentication with refresh tokens
- Role-based access control (RBAC)
- Rate limiting (SlowAPI)
- Input sanitization (Bleach)
- Prompt injection protection
- Audit logging
- OWASP security headers
- CSRF protection ready

## Testing

```bash
# Backend (80%+ coverage required)
cd backend && pytest

# Frontend (80%+ coverage required)
cd frontend && npm test
```

## Documentation

- [Project Overview](./docs/PROJECT_OVERVIEW.md) — **purpose, problems solved, industry value, and full lifecycle (start to finish)**
- [Workflow Guide](./docs/WORKFLOW.md) — complete end-to-end workflow documentation
- [System Architecture](./docs/ARCHITECTURE.md)
- [Database Schema](./docs/DATABASE_SCHEMA.md)
- [Production Deployment Guide](./docs/DEPLOYMENT.md)

## License

Proprietary — All rights reserved.
