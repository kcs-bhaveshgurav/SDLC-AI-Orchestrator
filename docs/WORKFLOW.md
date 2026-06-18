# SDLC AI Orchestrator — Workflow Guide

Complete documentation for the AI-powered SDLC workflow: from raw client requirements to production-ready delivery artifacts.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Workflow Pipeline](#2-workflow-pipeline)
3. [Prerequisites](#3-prerequisites)
4. [End-to-End User Journey](#4-end-to-end-user-journey)
5. [Stage-by-Stage Reference](#5-stage-by-stage-reference)
6. [Traceability Engine](#6-traceability-engine)
7. [Document Versioning](#7-document-versioning)
8. [Execution Modes](#8-execution-modes)
9. [API Reference](#9-api-reference)
10. [Role Permissions](#10-role-permissions)
11. [Data Storage Map](#11-data-storage-map)
12. [Export Workflow](#12-export-workflow)
13. [Error Handling & Prerequisites](#13-error-handling--prerequisites)
14. [Example Walkthrough](#14-example-walkthrough)
15. [Security in the Workflow](#15-security-in-the-workflow)

---

## 1. Overview

The **SDLC AI Orchestrator** automates the Software Development Life Cycle by transforming unstructured client input into structured, traceable artifacts using a chain of specialized AI agents.

### What the workflow produces

| Stage | Artifact | Primary audience |
|-------|----------|------------------|
| 0 | Raw Requirement | All stakeholders |
| 1 | Requirement Analysis | Business Analyst |
| 2 | BRD (Business Requirements Document) | Business Analyst, PM |
| 3 | PRD (Product Requirements Document) | Product Owner |
| 4 | User Stories | Agile team, PO |
| 5 | Developer Prompts | Developers, Architects |
| 6 | QA Test Cases | QA Engineers |

### Core principle: sequential context chaining

Each stage uses the **output of the previous stage** as AI context. The system never generates a PRD without a BRD, or test cases without user stories. This ensures consistency and auditability across the entire delivery chain.

---

## 2. Workflow Pipeline

### High-level flow

```mermaid
flowchart TD
    A[Client Requirement] --> B[Requirement Analyzer Agent]
    B --> C[BRD Generator Agent]
    C --> D[PRD Generator Agent]
    D --> E[User Story Generator Agent]
    E --> F[Developer Prompt Generator Agent]
    E --> G[QA Test Case Generator Agent]
    D --> F
    D --> G

    B --> T[Traceability Engine]
    C --> T
    D --> T
    E --> T
    F --> T
    G --> T

    T --> V[Traceability View]
    C --> X[Export PDF / DOCX]
    D --> X
```

### Sequential dependency chain

```
Requirement (v1, v2, …)
       │
       ▼  [auto if missing]
Requirement Analysis  ──►  RA-001
       │
       ▼
BRD  ──►  BRD-001
       │
       ▼
PRD  ──►  PRD-001
       │
       ├──────────────────────┐
       ▼                      ▼
User Stories (US-001…)   (PRD reused as context)
       │                      │
       ▼                      ▼
Dev Prompts              QA Test Cases (TC-001…)
(JSON: 7 prompt types)   (functional, security, performance, edge)
```

### Automatic prerequisite resolution

| When you trigger | System checks | Auto-runs if missing |
|------------------|---------------|----------------------|
| **Generate BRD** | Requirement Analysis exists? | Yes — runs Requirement Analyzer first |
| **Generate PRD** | BRD exists? | No — returns error |
| **Generate User Stories** | PRD exists? | No — returns error |
| **Generate Dev Prompts** | PRD exists? | No — returns error (user stories optional but recommended) |
| **Generate Test Cases** | PRD + User Stories exist? | No — returns error |

> **Tip:** Always run stages in order: **BRD → PRD → User Stories → Dev Prompts / Test Cases**.

---

## 3. Prerequisites

Before running the workflow, ensure the following are in place.

### System prerequisites

| Item | Requirement |
|------|-------------|
| Backend | Running at `http://localhost:8000` (or your deployed URL) |
| Database | PostgreSQL migrated (`alembic upgrade head`) |
| AI provider | At least one key configured: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY` |
| Authentication | Valid JWT token (login via UI or `/auth/login`) |
| Authorization | User role with `workflow:generate` permission |

### Project prerequisites

1. **Create a project** with name, description, industry, and technology stack.
2. **Upload or enter requirements** — at least one current requirement version must exist.
3. **Technology stack** (optional but recommended) — used by the Developer Prompt Generator for stack-specific implementation guidance.

### Requirement intake options

| Method | Source type | Supported formats |
|--------|-------------|-------------------|
| Text input | `text` | Plain text in UI |
| Markdown | `markdown` | `.md` files or pasted markdown |
| Meeting notes | `meeting_notes` | Text or uploaded notes |
| Document upload | `pdf`, `docx`, `upload` | PDF, DOCX, TXT, MD |

Requirements are **versioned**. When a new requirement is saved, the previous version is marked `is_current = false`.

---

## 4. End-to-End User Journey

### Step 1 — Login

Navigate to **http://localhost:4200/login**. Register or sign in with email and password. The system issues a JWT access token (30 min) and refresh token (7 days).

### Step 2 — Create a project

1. Go to **Projects → New Project**.
2. Fill in:
   - Project Name
   - Description
   - Industry
   - Technology Stack (e.g. `Python, FastAPI, Angular, PostgreSQL`)
   - Client information (optional)

### Step 3 — Upload requirements

1. Open the project → click **Requirements**.
2. Choose **Text Input** or **File Upload**.
3. Enter a title and requirement content.
4. Save — this creates **Requirement v1** (or increments version on update).

### Step 4 — Run the workflow pipeline

On the **Project Detail** page, use the **SDLC Workflow Pipeline** panel:

| Button | Action | Viewer route |
|--------|--------|--------------|
| Generate (BRD) | Runs analysis (if needed) + BRD | `/projects/{id}/brd` |
| Generate (PRD) | Generates PRD from BRD | `/projects/{id}/prd` |
| Generate (User Stories) | Parses JSON into story records | `/projects/{id}/stories` |
| Generate (Dev Prompts) | Creates 7 implementation prompts | `/projects/{id}/dev-prompts` |
| Generate (QA Test Cases) | Creates structured test suite | `/projects/{id}/qa` |

Each stage shows a progress indicator while the AI request is in flight.

### Step 5 — Review artifacts

- **BRD / PRD viewers** — rendered markdown with PDF/DOCX export buttons.
- **User Stories viewer** — cards with As a / I want / So that format, story points, and acceptance criteria.
- **Dev Prompts viewer** — expandable panels for each prompt type with copy-to-clipboard.
- **QA viewer** — tabbed by category: functional, security, performance, edge cases.

### Step 6 — Inspect traceability

On the Project Detail page, the **Traceability** section shows links such as:

```
requirement → requirement_analysis → brd → prd → user_story → test_case
```

### Step 7 — Export documents

From BRD or PRD viewers, click **PDF** or **DOCX** to download the latest document version.

---

## 5. Stage-by-Stage Reference

### Stage 0 — Requirement Intake (Manual)

**Not an AI agent** — this is human/client input stored before AI processing.

| Field | Description |
|-------|-------------|
| `title` | Short requirement title |
| `content` | Full requirement text |
| `source_type` | text, markdown, meeting_notes, pdf, docx, upload |
| `version` | Auto-incremented per project |
| `is_current` | Only one current version active |

**Stored in:** `requirements` table  
**API:** `POST /api/v1/projects/{id}/requirements`

---

### Stage 1 — Requirement Analyzer Agent

| Property | Value |
|----------|-------|
| **Role** | Senior Business Analyst |
| **Trigger** | Automatically when generating BRD if analysis is missing |
| **Input** | Current requirement (`title` + `content`) |
| **Output format** | Markdown |
| **Output document type** | `requirement_analysis` |

**Extracts:**
- Objectives
- Scope (in-scope / out-of-scope)
- Stakeholders
- Assumptions
- Risks
- Constraints

**ID convention:** `R-001`, `R-002`, …

**Traceability link created:**
```
requirement:{uuid}  →  requirement_analysis:RA-001
```

---

### Stage 2 — BRD Generator Agent

| Property | Value |
|----------|-------|
| **Role** | Senior Business Analyst |
| **Trigger** | `POST /api/v1/generate/brd` or UI **Generate** on BRD step |
| **Input** | Requirement Analysis document |
| **Output format** | Markdown |
| **Output document type** | `brd` |

**Sections generated:**
1. Executive Summary
2. Business Objectives
3. Scope
4. Functional Requirements (`FR-001`, `FR-002`, …)
5. Non-Functional Requirements (`NFR-001`, …)
6. Stakeholders
7. Risks
8. Assumptions
9. Dependencies

**Traceability link created:**
```
requirement_analysis:RA-001  →  brd:BRD-001
```

---

### Stage 3 — PRD Generator Agent

| Property | Value |
|----------|-------|
| **Role** | Senior Product Owner |
| **Trigger** | `POST /api/v1/generate/prd` |
| **Input** | BRD document |
| **Output format** | Markdown |
| **Output document type** | `prd` |

**Sections generated:**
1. Product Vision
2. Features (`F-001`, `F-002`, …)
3. User Personas
4. User Flows
5. Acceptance Criteria
6. Priorities (MoSCoW)
7. Release Plan

**Traceability link created:**
```
brd:BRD-001  →  prd:PRD-001
```

---

### Stage 4 — User Story Generator Agent

| Property | Value |
|----------|-------|
| **Role** | Agile Product Owner |
| **Trigger** | `POST /api/v1/generate/userstories` |
| **Input** | PRD document |
| **Output format** | JSON array |
| **Output document type** | `user_story` |

**Each story includes:**

```json
{
  "story_id": "US-001",
  "epic": "User Authentication",
  "title": "User Login",
  "as_a": "registered user",
  "i_want": "to log in with my email and password",
  "so_that": "I can access my dashboard",
  "acceptance_criteria": [
    "Valid credentials redirect to dashboard",
    "Invalid credentials show error message"
  ],
  "story_points": 3,
  "priority": "high",
  "prd_feature_id": "F-001"
}
```

**Stored in:**
- `documents` + `document_versions` (raw JSON)
- `user_stories` table (parsed records)

**Traceability link per story:**
```
prd:F-001  →  user_story:US-001
```

---

### Stage 5 — Developer Prompt Generator Agent

| Property | Value |
|----------|-------|
| **Role** | Principal Software Architect |
| **Trigger** | `POST /api/v1/generate/devprompt` |
| **Input** | PRD + User Stories + Project technology stack |
| **Output format** | JSON object |
| **Output document type** | `dev_prompt` |

**Output keys (7 implementation-ready prompts):**

| Key | Purpose | Target tool |
|-----|---------|-------------|
| `architecture_prompt` | System design, components, patterns | Cursor, Claude Code |
| `database_prompt` | Schema, migrations, indexes | Cursor, Codex |
| `api_prompt` | REST endpoints, OpenAPI, validation | Cursor, ChatGPT |
| `frontend_prompt` | UI components, routing, state | Cursor, Claude Code |
| `backend_prompt` | Services, business logic, workers | Cursor, Codex |
| `security_prompt` | Auth, RBAC, OWASP controls | All AI coding tools |
| `deployment_prompt` | Docker, CI/CD, production config | All AI coding tools |

Prompts reference user story IDs and the project's technology stack for context-aware output.

---

### Stage 6 — QA Test Case Generator Agent

| Property | Value |
|----------|-------|
| **Role** | Senior QA Engineer |
| **Trigger** | `POST /api/v1/generate/testcases` |
| **Input** | PRD + User Stories |
| **Output format** | JSON array |
| **Output document type** | `test_case` |

**Test categories:**

| Category | Subcategories | Examples |
|----------|---------------|----------|
| `functional` | positive, negative | Happy path login, invalid input |
| `security` | authentication, authorization, input_validation | JWT expiry, RBAC denial, XSS |
| `performance` | load, stress, concurrency | 100 concurrent users |
| `edge_case` | boundary testing | Max field length, empty payload |

**Each test case:**

```json
{
  "test_id": "TC-001",
  "category": "functional",
  "subcategory": "positive",
  "title": "Successful user login",
  "description": "Verify user can log in with valid credentials",
  "preconditions": "User account exists and is active",
  "steps": ["Navigate to login", "Enter valid email and password", "Click Sign In"],
  "expected_result": "User is redirected to dashboard",
  "priority": "high",
  "related_story_id": "US-001"
}
```

**Stored in:**
- `documents` + `document_versions` (raw JSON)
- `test_cases` table (parsed records)

**Traceability link (when `related_story_id` present):**
```
user_story:US-001  →  test_case:TC-001
```

---

## 6. Traceability Engine

### Purpose

Maintain a **complete audit trail** from original client requirement through every derived artifact. This supports compliance, impact analysis, and sprint planning.

### Full traceability chain example

```
Requirement (DB UUID)
    │
    ▼
requirement_analysis : RA-001
    │
    ▼
brd : BRD-001
    │
    ▼
prd : PRD-001
    │
    ├──► user_story : US-001  (from prd feature F-001)
    ├──► user_story : US-002  (from prd feature F-002)
    │
    ├──► test_case : TC-001  (linked to US-001)
    └──► test_case : TC-002  (linked to US-002)
```

### How links are stored

Table: `traceability_links`

| Column | Example |
|--------|---------|
| `source_type` | `prd` |
| `source_id` | `F-001` |
| `target_type` | `user_story` |
| `target_id` | `US-001` |
| `relationship_type` | `derives_from` |

### Viewing traceability

**UI:** Project Detail page → Traceability section  
**API:** `GET /api/v1/projects/{id}/traceability`

```json
{
  "project_id": "uuid",
  "links": [
    {
      "source_type": "requirement",
      "source_id": "abc-123",
      "target_type": "requirement_analysis",
      "target_id": "RA-001",
      "relationship_type": "derives_from"
    }
  ]
}
```

---

## 7. Document Versioning

Every AI-generated artifact is stored with full version history.

### Tables involved

```
documents          → one row per document type per project
document_versions  → one row per generation (version 1, 2, 3…)
ai_generations     → metadata for each AI call (provider, tokens, duration)
```

### Version behavior

| Action | Result |
|--------|--------|
| First BRD generation | Creates `documents` row + `document_versions` v1 |
| Re-generate BRD | Increments to v2, v3, … — previous versions retained |
| View document | Always shows **latest version** content |

### Generation metadata (`ai_generations`)

| Field | Description |
|-------|-------------|
| `status` | pending → processing → completed / failed |
| `provider` | openai, anthropic, gemini |
| `model` | e.g. gpt-4o, claude-3-5-sonnet |
| `tokens_used` | Total tokens consumed |
| `duration_ms` | Generation time in milliseconds |
| `error_message` | Populated on failure |

---

## 8. Execution Modes

### Synchronous (default)

```json
{
  "project_id": "your-project-uuid",
  "async_mode": false
}
```

- API waits for AI completion
- Returns full `output_content` in response
- Best for: interactive UI, small-to-medium documents

### Asynchronous (Celery)

```json
{
  "project_id": "your-project-uuid",
  "async_mode": true
}
```

- Queues job to Celery worker via Redis
- Returns immediately with `status: pending` and Celery task ID
- Best for: large documents, batch processing, production scale

**Requires:** Celery worker running (`celery -A app.workers.celery_app worker`)

### AI provider selection

Override default provider per request:

```json
{
  "project_id": "your-project-uuid",
  "provider": "anthropic",
  "model": "claude-3-5-sonnet-20241022"
}
```

| Provider | Config key | Default model |
|----------|------------|---------------|
| OpenAI | `OPENAI_API_KEY` | `gpt-4o` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-5-sonnet-20241022` |
| Gemini | `GEMINI_API_KEY` | `gemini-1.5-pro` |

---

## 9. API Reference

### Authentication header

```
Authorization: Bearer <access_token>
```

### Generate endpoints

All accept the same request body:

```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "provider": "openai",
  "model": "gpt-4o",
  "async_mode": false
}
```

| Method | Endpoint | Permission required |
|--------|----------|---------------------|
| POST | `/api/v1/generate/brd` | `workflow:generate` |
| POST | `/api/v1/generate/prd` | `workflow:generate` |
| POST | `/api/v1/generate/userstories` | `workflow:generate` |
| POST | `/api/v1/generate/devprompt` | `workflow:generate` |
| POST | `/api/v1/generate/testcases` | `workflow:generate` |

### Response format

```json
{
  "id": "generation-uuid",
  "project_id": "project-uuid",
  "generation_type": "brd",
  "status": "completed",
  "provider": "openai",
  "model": "gpt-4o",
  "output_content": "# Business Requirements Document\n\n...",
  "error_message": null,
  "created_at": "2026-06-16T10:00:00Z",
  "completed_at": "2026-06-16T10:00:45Z"
}
```

### Supporting endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/projects/{id}/requirements` | Create requirement |
| POST | `/api/v1/projects/{id}/requirements/upload` | Upload PDF/DOCX/MD |
| GET | `/api/v1/projects/{id}/requirements` | List requirement versions |
| GET | `/api/v1/projects/{id}/documents/{type}` | Get latest document |
| GET | `/api/v1/projects/{id}/user-stories` | List parsed stories |
| GET | `/api/v1/projects/{id}/test-cases` | List parsed test cases |
| GET | `/api/v1/projects/{id}/traceability` | Traceability graph |
| POST | `/api/v1/export/pdf` | Export document as PDF |
| POST | `/api/v1/export/docx` | Export document as DOCX |

**Document types for GET/export:** `requirement_analysis`, `brd`, `prd`, `user_story`, `dev_prompt`, `test_case`

### cURL example — full pipeline

```bash
# 1. Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"yourpassword"}' \
  | jq -r '.access_token')

# 2. Create project
PROJECT=$(curl -s -X POST http://localhost:8000/api/v1/projects \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"E-Commerce Platform","technology_stack":"Python, Angular, PostgreSQL"}' \
  | jq -r '.id')

# 3. Add requirement
curl -s -X POST "http://localhost:8000/api/v1/projects/$PROJECT/requirements" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Online Store MVP",
    "content": "Build an e-commerce platform with product catalog, shopping cart, checkout, and admin dashboard.",
    "source_type": "text"
  }'

# 4. Generate BRD (auto-runs requirement analysis)
curl -s -X POST http://localhost:8000/api/v1/generate/brd \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT\"}"

# 5. Generate PRD
curl -s -X POST http://localhost:8000/api/v1/generate/prd \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT\"}"

# 6. Generate User Stories
curl -s -X POST http://localhost:8000/api/v1/generate/userstories \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT\"}"

# 7. Generate Dev Prompts
curl -s -X POST http://localhost:8000/api/v1/generate/devprompt \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT\"}"

# 8. Generate Test Cases
curl -s -X POST http://localhost:8000/api/v1/generate/testcases \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"project_id\":\"$PROJECT\"}"

# 9. View traceability
curl -s "http://localhost:8000/api/v1/projects/$PROJECT/traceability" \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## 10. Role Permissions

Who can run each part of the workflow:

| Role | Upload requirements | Generate artifacts | View documents | Export | Run QA generation |
|------|:-------------------:|:------------------:|:--------------:|:------:|:-----------------:|
| Admin | ✅ | ✅ | ✅ | ✅ | ✅ |
| Manager | ✅ | ✅ | ✅ | ✅ | ❌ |
| Business Analyst | ✅ | ✅ | ✅ | ✅ | ❌ |
| Developer | ❌ | ❌ | ✅ | ✅ | ❌ |
| QA | ❌ | ✅ (test cases) | ✅ | ✅ | ✅ |

---

## 11. Data Storage Map

| Workflow stage | Primary table | Structured parse table |
|----------------|---------------|------------------------|
| Requirement intake | `requirements` | — |
| Requirement analysis | `documents` + `document_versions` | — |
| BRD | `documents` + `document_versions` | — |
| PRD | `documents` + `document_versions` | — |
| User stories | `documents` + `document_versions` | `user_stories` |
| Dev prompts | `documents` + `document_versions` | — (JSON in content) |
| QA test cases | `documents` + `document_versions` | `test_cases` |
| All AI calls | `ai_generations` | — |
| Traceability | `traceability_links` | — |
| Audit trail | `audit_logs` | — |

---

## 12. Export Workflow

After generation, documents can be exported from the UI or API.

### Supported formats

| Format | Endpoint | MIME type |
|--------|----------|-----------|
| PDF | `POST /api/v1/export/pdf` | `application/pdf` |
| DOCX | `POST /api/v1/export/docx` | Word document |
| Markdown | Stored natively in `document_versions.content` | `text/markdown` |

### Export request

```json
{
  "project_id": "project-uuid",
  "document_type": "brd",
  "format": "pdf"
}
```

Export uses the **latest version** of the specified document type. BRD and PRD export best from markdown content; user stories and test cases export as structured text.

---

## 13. Error Handling & Prerequisites

### Common errors

| HTTP | Message | Cause | Resolution |
|------|---------|-------|------------|
| 400 | `No current requirement found for project` | No requirement uploaded | Add requirement first |
| 400 | `BRD required before PRD generation` | Skipped BRD step | Generate BRD first |
| 400 | `PRD required before user story generation` | Skipped PRD step | Generate PRD first |
| 400 | `PRD and user stories required before test case generation` | Missing stories | Generate user stories first |
| 401 | `Not authenticated` | Missing/expired JWT | Login or refresh token |
| 403 | `Insufficient permissions` | Role lacks permission | Contact admin |
| 404 | `Document not found` | Stage not yet generated | Run workflow step |
| 500 | AI provider error | Invalid API key or rate limit | Check `.env` keys |

### Generation failure handling

When AI generation fails:
- `ai_generations.status` = `failed`
- `ai_generations.error_message` contains the error
- No new document version is created
- User can retry the same endpoint

### Re-generation

Re-running a stage creates a **new document version** without deleting previous versions. Traceability links from the new run are appended to the project's link graph.

---

## 14. Example Walkthrough

### Scenario: Build a task management SaaS

**Input requirement:**
> "We need a task management application for software teams. Users should create projects, add tasks, assign team members, track status, and receive email notifications."

**Step 1 — Requirement Analysis output (excerpt):**
```markdown
## Objectives
- R-001: Enable team-based task management
- R-002: Support project and task hierarchy
- R-003: Provide notification system

## Stakeholders
- Product Owner, Development Team, End Users
```

**Step 2 — BRD output (excerpt):**
```markdown
## Functional Requirements
- FR-001: User registration and authentication
- FR-002: Project CRUD operations
- FR-003: Task assignment and status workflow
- FR-004: Email notification service

## Non-Functional Requirements
- NFR-001: System shall support 500 concurrent users
- NFR-002: API response time under 200ms at p95
```

**Step 3 — PRD output (excerpt):**
```markdown
## Features
- F-001: User Authentication (Must Have)
- F-002: Project Management (Must Have)
- F-003: Task Board (Must Have)
- F-004: Notifications (Should Have)
```

**Step 4 — User Story (example):**
```
US-001 | Epic: Authentication
As a team lead
I want to invite members to my project
So that we can collaborate on tasks

Acceptance Criteria:
- Invite sent via email
- Invitee can accept and join project
Story Points: 5 | Priority: high
```

**Step 5 — Dev Prompt (example key):**
```json
{
  "architecture_prompt": "Design a multi-tenant task management SaaS using Python/FastAPI backend, Angular frontend, PostgreSQL. Reference US-001 for invite flow. Include JWT auth, RBAC, and Celery for email notifications..."
}
```

**Step 6 — Test Case (example):**
```
TC-001 | functional / positive
Title: Successful project invitation
Related Story: US-001
Steps:
1. Log in as team lead
2. Navigate to project settings
3. Enter invitee email and send invite
Expected: Invitation email sent, pending invite visible in members list
```

**Traceability result:**
```
requirement → RA-001 → BRD-001 → PRD-001 → US-001 → TC-001
```

---

## 15. Security in the Workflow

Every workflow request passes through these controls before reaching the AI provider:

| Control | Implementation |
|---------|----------------|
| Authentication | JWT Bearer token required |
| Authorization | RBAC `workflow:generate` check |
| Input sanitization | Bleach XSS stripping on all text |
| Prompt injection filter | Strips known injection patterns from user content |
| Rate limiting | SlowAPI — configurable requests/minute |
| Audit logging | Every generation logged with user, IP, action |
| Secure headers | HSTS, CSP, X-Frame-Options on all responses |

User-provided requirement content is sanitized **before** being embedded in AI prompts. System prompts are fixed templates and never accept user override.

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│  SDLC AI WORKFLOW — QUICK REFERENCE                         │
├─────────────────────────────────────────────────────────────┤
│  1. Create Project                                          │
│  2. Upload Requirement                                      │
│  3. Generate BRD      (auto: Requirement Analysis)          │
│  4. Generate PRD                                            │
│  5. Generate Stories                                        │
│  6. Generate Dev Prompts                                    │
│  7. Generate Test Cases                                     │
│  8. Review Traceability + Export                            │
├─────────────────────────────────────────────────────────────┤
│  Order matters: BRD → PRD → Stories → Dev/QA              │
│  Re-run any stage to create new document version            │
│  API docs: http://localhost:8000/docs                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Related Documentation

- [System Architecture](./ARCHITECTURE.md)
- [Database Schema](./DATABASE_SCHEMA.md)
- [Production Deployment](./DEPLOYMENT.md)
- [Project README](../README.md)
