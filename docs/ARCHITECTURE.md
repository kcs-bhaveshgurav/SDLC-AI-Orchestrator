# System Architecture

## Overview

SDLC AI Orchestrator is a multi-tier SaaS application that automates the transformation of client requirements into structured SDLC artifacts using AI-powered workflow orchestration.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                              │
│  Angular 20 SPA (Material UI, Dark Mode, Responsive)           │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTPS / REST
┌──────────────────────────▼──────────────────────────────────────┐
│                      API Gateway Layer                             │
│  FastAPI + JWT Auth + Rate Limiting + Security Headers            │
└──────────────────────────┬──────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
│  Auth Module │  │ Project Mgmt │  │ Workflow API │
│  RBAC/JWT    │  │ Requirements │  │ Generate/Export│
└──────────────┘  └──────────────┘  └───────┬──────┘
                                            │
                           ┌────────────────┼────────────────┐
                           │                │                │
                    ┌──────▼──────┐  ┌─────▼─────┐  ┌──────▼──────┐
                    │ AI Workflow │  │  Celery   │  │ Traceability│
                    │   Engine    │  │  Workers  │  │   Engine    │
                    └──────┬──────┘  └─────┬─────┘  └─────────────┘
                           │               │
                    ┌──────▼───────────────▼──────┐
                    │      AI Provider Layer       │
                    │  OpenAI │ Anthropic │ Gemini │
                    └─────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
│  PostgreSQL  │  │    Redis     │  │ File Storage │
│  (Primary)   │  │ Queue/Cache  │  │  Uploads     │
└──────────────┘  └──────────────┘  └──────────────┘
```

## AI Workflow Engine

The workflow engine processes artifacts sequentially, using each stage's output as context for the next:

| Stage | Agent Role | Input | Output |
|-------|-----------|-------|--------|
| 1 | Requirement Analyzer | Raw requirements | Structured analysis (R-xxx IDs) |
| 2 | BRD Generator | Analysis | Business Requirements Document |
| 3 | PRD Generator | BRD | Product Requirements Document |
| 4 | User Story Generator | PRD | Epics, stories, acceptance criteria |
| 5 | Dev Prompt Generator | PRD + Stories | Architecture, API, DB, security prompts |
| 6 | QA Test Generator | PRD + Stories | Functional, security, performance tests |

## Traceability Engine

Every artifact maintains bidirectional links:

```
R-001 → RA-001 → BRD Section 2 → F-001 → US-001 → DEV-001 → TC-001
```

Stored in `traceability_links` table with source/target type and ID mappings.

## Security Architecture

- **Authentication**: JWT access tokens (30 min) + refresh tokens (7 days)
- **Authorization**: RBAC with permission matrix per role
- **Input Protection**: Bleach sanitization + prompt injection filtering
- **Rate Limiting**: SlowAPI per-IP rate limits
- **Audit**: All mutations logged with user, IP, and action details
- **Headers**: HSTS, CSP, X-Frame-Options, X-Content-Type-Options

## Scalability

- Async FastAPI with SQLAlchemy async sessions
- Celery workers for long-running AI generations
- Redis for task queue and caching
- Horizontal scaling via Docker Compose / Kubernetes
- Stateless API servers behind load balancer

## Data Flow

1. User uploads requirement (text/file)
2. Requirement versioned and stored
3. User triggers workflow generation
4. AI engine calls provider with sanitized prompts
5. Output stored as document version
6. Structured data parsed into user_stories / test_cases tables
7. Traceability links created automatically
8. User views/exports artifacts

See **[Workflow Guide](./WORKFLOW.md)** for the complete step-by-step workflow documentation.
