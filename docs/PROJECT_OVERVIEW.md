# SDLC AI Orchestrator — Project Overview

Complete guide to what this platform is, why it exists, how it works from start to finish, and the value it delivers to software delivery teams and organizations.

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Project Purpose](#2-project-purpose)
3. [Problems This Project Solves](#3-problems-this-project-solves)
4. [Industry Value & Use Cases](#4-industry-value--use-cases)
5. [How the System Works](#5-how-the-system-works)
6. [Complete Lifecycle: Planning to Execution](#6-complete-lifecycle-planning-to-execution)
7. [Stakeholder Roles & Responsibilities](#7-stakeholder-roles--responsibilities)
8. [Technology Foundation](#8-technology-foundation)
9. [Success Criteria & Project Completion](#9-success-criteria--project-completion)
10. [Related Documentation](#10-related-documentation)

---

## 1. Executive Summary

**SDLC AI Orchestrator** is an AI-powered SaaS platform that transforms unstructured client requirements into a complete, traceable set of software delivery artifacts across the Software Development Life Cycle (SDLC).

Instead of teams manually writing BRDs, PRDs, user stories, developer implementation guides, and QA test cases from scratch — often inconsistently and without traceability — this platform chains specialized AI agents in a governed pipeline. Each stage uses the output of the previous stage as context, ensuring consistency from the original requirement all the way to test cases.

**In one sentence:** Upload what the client wants → get production-ready planning, development, and QA artifacts with full audit trail.

---

## 2. Project Purpose

### Primary goal

Automate and standardize the **requirements-to-delivery** transformation process so that software teams can move from raw client input to actionable delivery artifacts faster, with higher quality, and with complete traceability.

### What the platform does

| Capability | Description |
|------------|-------------|
| **Requirement intake** | Accept text, markdown, meeting notes, PDF, or DOCX uploads with version history |
| **AI workflow orchestration** | Run a sequential chain of 6 specialized AI agents |
| **Artifact generation** | Produce BRD, PRD, user stories, developer prompts, and QA test cases |
| **Traceability** | Link every artifact back to its source requirement and upstream documents |
| **Collaboration & governance** | Role-based access, audit logging, document versioning, and export |
| **AI coding assistant readiness** | Generate stack-specific implementation prompts for tools like Cursor, Claude Code, and Codex |

### What the platform does NOT do

- It does **not** write production application code directly
- It does **not** replace human review, approval, or sprint planning decisions
- It does **not** deploy software to production

The platform accelerates **planning and specification** — the phases where miscommunication and rework are most expensive.

---

## 3. Problems This Project Solves

### 3.1 Requirements ambiguity and rework

**Problem:** Client requirements arrive as emails, meeting notes, PDFs, or verbal descriptions. Business analysts spend days interpreting them, and misinterpretation causes costly rework during development.

**Solution:** The Requirement Analyzer Agent structures raw input into objectives, scope, stakeholders, risks, and constraints with traceable IDs (`R-001`, `R-002`, …).

### 3.2 Inconsistent documentation across projects

**Problem:** Different analysts and product owners produce BRDs and PRDs in different formats. Teams waste time reconciling documents and miss requirements.

**Solution:** Fixed AI agent templates enforce consistent section structures (Executive Summary, Functional Requirements, Features, MoSCoW priorities, etc.) across every project.

### 3.3 Broken traceability chain

**Problem:** In traditional delivery, it is difficult to answer: *"Which test case validates which user story, which came from which feature, which came from which business requirement?"* Impact analysis and compliance audits suffer.

**Solution:** The Traceability Engine automatically creates bidirectional links at every stage:

```
Requirement → RA-001 → BRD-001 → PRD-001 → US-001 → TC-001
```

### 3.4 Slow handoff from business to engineering

**Problem:** Developers receive vague PRDs and must infer architecture, API design, database schema, and security controls on their own.

**Solution:** The Developer Prompt Generator produces seven implementation-ready prompts (architecture, database, API, frontend, backend, security, deployment) tailored to the project's technology stack and user stories.

### 3.5 QA starting too late with incomplete coverage

**Problem:** Test cases are often written after development begins, missing security, performance, and edge-case scenarios.

**Solution:** The QA Test Case Generator creates structured test suites (functional, security, performance, edge cases) linked to user stories before coding starts.

### 3.4 Manual, repetitive documentation work

**Problem:** Writing BRDs, PRDs, and user stories is time-consuming and repetitive. Senior staff spend hours on boilerplate instead of strategic decisions.

**Solution:** AI agents handle first-draft generation in minutes. Humans review, refine, and approve — a **human-in-the-loop** model.

### 3.7 No audit trail for AI-assisted decisions

**Problem:** When teams use ad-hoc ChatGPT sessions, there is no record of what was generated, when, by whom, or from which input.

**Solution:** Every AI generation is logged in `ai_generations` with provider, model, tokens, duration, and status. Document versions are immutable. Audit logs capture user actions.

### 3.8 Security risks in AI workflows

**Problem:** Pasting client data into public AI tools risks prompt injection, data leakage, and XSS in stored content.

**Solution:** Built-in JWT authentication, RBAC, input sanitization (Bleach), prompt injection filtering, rate limiting, and audit logging.

---

## 4. Industry Value & Use Cases

### Who benefits

| Industry segment | How they benefit |
|------------------|------------------|
| **IT services & consulting** | Faster proposal-to-delivery documentation for client engagements |
| **Product companies / SaaS startups** | Rapid MVP scoping from founder ideas to sprint-ready stories |
| **Enterprise IT departments** | Standardized BRD/PRD templates for internal system builds |
| **Digital agencies** | Consistent client deliverables across multiple concurrent projects |
| **Government & regulated industries** | Traceability and audit trails for compliance (SOX, HIPAA-adjacent workflows) |
| **Agile coaching & PMO offices** | Enforce SDLC best practices and documentation standards at scale |

### Typical use cases

1. **Client discovery → SOW preparation** — Turn discovery notes into a structured BRD for statements of work
2. **Greenfield product kickoff** — Go from product idea to PRD + user stories in a single working session
3. **Legacy system modernization** — Document existing business rules as structured requirements before re-platforming
4. **AI-assisted development kickoff** — Feed developer prompts directly into Cursor or similar tools to bootstrap codebase scaffolding
5. **QA test planning** — Generate comprehensive test matrices before sprint 1 development begins
6. **Change impact analysis** — When requirements change (v2), trace which stories and test cases are affected

### Measurable business outcomes

| Metric | Expected improvement |
|--------|---------------------|
| Time to first BRD/PRD | Days → hours |
| Documentation consistency | Standardized templates across all projects |
| Traceability coverage | 100% automated linking requirement → test case |
| Developer onboarding time | Pre-built architecture/API/DB prompts reduce ramp-up |
| QA test coverage at sprint start | Test cases available before code is written |
| Audit readiness | Full generation history and version control |

---

## 5. How the System Works

### 5.1 High-level architecture

```
┌──────────────────────────────────────────────────────────────┐
│  Angular 20 Frontend (Material UI)                           │
│  Login → Dashboard → Projects → Workflow → Document Viewers  │
└────────────────────────────┬─────────────────────────────────┘
                             │ REST API (JWT)
┌────────────────────────────▼─────────────────────────────────┐
│  FastAPI Backend                                             │
│  Auth │ Projects │ Requirements │ Workflow │ Export        │
└────────────────────────────┬─────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
  Workflow Engine      Celery Workers       Traceability Engine
        │                    │
        ▼                    ▼
  AI Providers          Redis Queue
  (OpenAI / Anthropic / Gemini)
        │
        ▼
  PostgreSQL (data) + File Storage (uploads)
```

### 5.2 The AI workflow pipeline

The core innovation is **sequential context chaining** — each AI agent receives the output of the previous stage, never generating artifacts in isolation.

```mermaid
flowchart LR
    A[Client Requirement] --> B[Requirement Analyzer]
    B --> C[BRD Generator]
    C --> D[PRD Generator]
    D --> E[User Story Generator]
    D --> F[Developer Prompt Generator]
    E --> F
    E --> G[QA Test Case Generator]
    D --> G

    B & C & D & E & F & G --> T[Traceability Engine]
    T --> V[Traceability View]
    C & D --> X[Export PDF / DOCX]
```

### 5.3 Stage summary

| Stage | Agent role | Input | Output | Format |
|-------|-----------|-------|--------|--------|
| 0 | Human / Client | — | Raw requirement | Text / file |
| 1 | Requirement Analyzer | Requirement | Structured analysis | Markdown |
| 2 | BRD Generator | Analysis | Business Requirements Document | Markdown |
| 3 | PRD Generator | BRD | Product Requirements Document | Markdown |
| 4 | User Story Generator | PRD | Epics, stories, acceptance criteria | JSON |
| 5 | Developer Prompt Generator | PRD + Stories + Tech stack | 7 implementation prompts | JSON |
| 6 | QA Test Generator | PRD + Stories | Functional, security, performance, edge tests | JSON |

### 5.4 Prerequisite enforcement

The system enforces correct ordering to prevent inconsistent artifacts:

| Trigger | Prerequisite | Auto-resolves? |
|---------|--------------|----------------|
| Generate BRD | Requirement exists | Yes — runs Requirement Analysis first if missing |
| Generate PRD | BRD exists | No — returns error |
| Generate User Stories | PRD exists | No — returns error |
| Generate Dev Prompts | PRD exists | No — user stories recommended |
| Generate Test Cases | PRD + User Stories exist | No — returns error |

### 5.5 Data flow (technical)

1. User uploads or enters a requirement → stored in `requirements` table (versioned)
2. User triggers a workflow stage → `WorkflowEngine` loads prerequisite documents
3. Input is sanitized (XSS + prompt injection filtering) → sent to AI provider
4. AI response stored in `ai_generations` → content saved as new `document_version`
5. Structured outputs (stories, test cases) parsed into dedicated tables
6. `traceability_links` created automatically between source and target artifacts
7. User reviews in UI viewers → exports PDF/DOCX as needed

---

## 6. Complete Lifecycle: Planning to Execution

This section describes the **full project journey** from the moment a client expresses a need to the point where development and QA teams have everything they need to build and test the software.

### Phase 0 — Platform setup (one-time)

| Step | Action | Owner |
|------|--------|-------|
| 0.1 | Deploy platform (Docker Compose or production environment) | DevOps / Admin |
| 0.2 | Configure AI provider API keys (OpenAI, Anthropic, or Gemini) | Admin |
| 0.3 | Run database migrations (`alembic upgrade head`) | DevOps |
| 0.4 | Create user accounts and assign roles | Admin |

**Exit criteria:** Platform accessible, AI provider connected, users can log in.

---

### Phase 1 — Project initiation (Planning starts)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 1.1 | Register / log in to the platform | All users | JWT session |
| 1.2 | Create a new project with name, description, industry, technology stack, and client info | Manager / BA | `projects` record |
| 1.3 | Navigate to project detail page | All stakeholders | Project dashboard |

**Exit criteria:** Project exists with metadata that guides AI context (especially technology stack).

---

### Phase 2 — Requirement gathering (Planning continues)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 2.1 | Collect client requirements (meetings, emails, documents) | BA / Manager | — |
| 2.2 | Upload or enter requirements in the platform (text, markdown, PDF, DOCX) | BA | `requirements` v1 |
| 2.3 | Review and refine requirement content | BA + Client | Updated requirement text |
| 2.4 | Save new versions when requirements change | BA | `requirements` v2, v3… |

**Exit criteria:** At least one current requirement version (`is_current = true`) exists.

---

### Phase 3 — Business analysis (AI-assisted planning)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 3.1 | Click **Generate BRD** on project detail page | BA | Triggers Requirement Analysis (auto) + BRD |
| 3.2 | Review Requirement Analysis — objectives, scope, risks, stakeholders | BA | `requirement_analysis` document |
| 3.3 | Review BRD — functional/non-functional requirements, dependencies | BA + PM | `brd` document |
| 3.4 | Export BRD as PDF/DOCX for client sign-off | BA | Downloaded file |
| 3.5 | Iterate: re-generate or manually refine if client feedback requires changes | BA | New document version |

**Exit criteria:** Approved BRD with traceable requirement IDs (`FR-001`, `NFR-001`, …).

---

### Phase 4 — Product definition (AI-assisted planning)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 4.1 | Click **Generate PRD** | Product Owner / BA | `prd` document |
| 4.2 | Review features, personas, user flows, MoSCoW priorities | PO | PRD with `F-001`, `F-002`, … |
| 4.3 | Validate release plan against business timeline | PM + PO | Approved PRD |
| 4.4 | Export PRD for stakeholder distribution | PO | Downloaded file |

**Exit criteria:** Approved PRD mapped to BRD requirements.

---

### Phase 5 — Agile breakdown (Sprint planning input)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 5.1 | Click **Generate User Stories** | PO / BA | `user_stories` records |
| 5.2 | Review stories — epics, acceptance criteria, story points, priorities | PO + Team | Story cards in UI |
| 5.3 | Import stories into sprint backlog (Jira, Azure DevOps, etc.) | PO | External tool |
| 5.4 | Conduct sprint planning using generated story points as starting estimates | Scrum Team | Sprint backlog |

**Exit criteria:** Sprint-ready user stories with acceptance criteria linked to PRD features.

---

### Phase 6 — Development preparation (Execution begins)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 6.1 | Click **Generate Dev Prompts** | Architect / Lead Dev | 7 JSON prompts |
| 6.2 | Review architecture, database, API, frontend, backend, security, deployment prompts | Architect | Validated prompts |
| 6.3 | Feed prompts into AI coding assistants (Cursor, Claude Code, Codex) | Developers | Code scaffolding |
| 6.4 | Developers implement features per user stories | Developers | Application code |
| 6.5 | Reference story IDs (`US-001`) during implementation for traceability | Developers | Code + commits |

**Exit criteria:** Development underway with clear technical direction and story-level traceability.

---

### Phase 7 — Quality assurance preparation (Parallel to development)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 7.1 | Click **Generate QA Test Cases** | QA Engineer | `test_cases` records |
| 7.2 | Review test suites — functional, security, performance, edge cases | QA Lead | Test plan |
| 7.3 | Map test cases to user stories via `related_story_id` | QA | Traceability links |
| 7.4 | Import test cases into test management tool | QA | External tool |
| 7.5 | Execute tests as development completes each story | QA | Test results |

**Exit criteria:** Test coverage defined before or during development, linked to user stories.

---

### Phase 8 — Traceability review & governance (Ongoing)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 8.1 | View traceability graph on project detail page | PM / BA / QA | Full link chain |
| 8.2 | Perform impact analysis when requirements change | BA | Affected stories/tests identified |
| 8.3 | Review audit logs for compliance | Admin / Manager | `audit_logs` |
| 8.4 | Re-generate affected artifacts after requirement v2 upload | BA | New document versions |

**Exit criteria:** Complete audit trail from requirement to test case, with version history.

---

### Phase 9 — Project completion (Delivery wrap-up)

| Step | Action | Owner | System artifact |
|------|--------|-------|-----------------|
| 9.1 | All user stories implemented and tested | Dev + QA | Completed sprint(s) |
| 9.2 | All linked test cases pass | QA | Test report |
| 9.3 | Final BRD/PRD exported for client delivery documentation | BA | PDF/DOCX |
| 9.4 | Traceability report confirms 100% requirement coverage | PM | Traceability view |
| 9.5 | Project archived in platform | Manager | `status = archived` |

**Exit criteria:** Software delivered, all artifacts exported, project archived with full history retained.

---

### Lifecycle diagram

```mermaid
flowchart TD
    subgraph P0["Phase 0: Setup"]
        S1[Deploy Platform]
        S2[Configure AI Keys]
        S3[Create Users & Roles]
    end

    subgraph P1["Phase 1: Initiation"]
        I1[Create Project]
        I2[Set Tech Stack & Client Info]
    end

    subgraph P2["Phase 2: Requirements"]
        R1[Gather Client Input]
        R2[Upload Requirement v1]
    end

    subgraph P3["Phase 3: Business Analysis"]
        B1[Generate BRD]
        B2[Review & Approve BRD]
        B3[Export for Sign-off]
    end

    subgraph P4["Phase 4: Product Definition"]
        P1a[Generate PRD]
        P2a[Review Features & Priorities]
    end

    subgraph P5["Phase 5: Agile Breakdown"]
        A1[Generate User Stories]
        A2[Sprint Planning]
    end

    subgraph P6["Phase 6: Development"]
        D1[Generate Dev Prompts]
        D2[AI-Assisted Coding]
        D3[Implement Stories]
    end

    subgraph P7["Phase 7: QA"]
        Q1[Generate Test Cases]
        Q2[Execute Tests]
    end

    subgraph P8["Phase 8: Governance"]
        G1[Traceability Review]
        G2[Audit & Version Control]
    end

    subgraph P9["Phase 9: Completion"]
        C1[All Stories Done]
        C2[All Tests Pass]
        C3[Export & Archive]
    end

    P0 --> P1 --> P2 --> P3 --> P4 --> P5
    P5 --> P6
    P5 --> P7
    P6 --> P8
    P7 --> P8
    P8 --> P9
```

---

## 7. Stakeholder Roles & Responsibilities

The platform supports five RBAC roles aligned with real SDLC team structures:

| Role | Planning phase | Execution phase | Platform permissions |
|------|---------------|-----------------|---------------------|
| **Admin** | Platform governance | User management | Full access |
| **Manager** | Project oversight, client liaison | Delivery tracking | Projects, requirements, workflow, audit |
| **Business Analyst** | Requirement intake, BRD/PRD generation | Change management | Requirements, workflow, export |
| **Developer** | Review dev prompts | Implementation | Read documents, export |
| **QA Engineer** | Review test case generation | Test execution | Test case generation, read, export |

### RACI matrix (simplified)

| Activity | BA | PO/PM | Architect | Developer | QA | Admin |
|----------|:--:|:-----:|:---------:|:---------:|:--:|:-----:|
| Upload requirements | R | A | — | — | — | — |
| Generate BRD/PRD | R | A | C | I | I | — |
| Generate user stories | C | R/A | I | C | I | — |
| Generate dev prompts | I | I | R/A | C | — | — |
| Generate test cases | I | I | — | I | R/A | — |
| Review traceability | C | R | I | I | C | A |
| Platform administration | — | — | — | — | — | R/A |

*R = Responsible, A = Accountable, C = Consulted, I = Informed*

---

## 8. Technology Foundation

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Angular 20, Angular Material | SPA with document viewers, workflow controls |
| Backend API | Python 3.12+, FastAPI | REST API, JWT auth, workflow orchestration |
| Database | PostgreSQL, SQLAlchemy, Alembic | Persistent storage with migrations |
| Task queue | Redis, Celery | Async AI generation for large documents |
| AI | OpenAI, Anthropic, Gemini | Multi-provider AI agent execution |
| Security | JWT, RBAC, Bleach, SlowAPI | Authentication, authorization, input protection |
| DevOps | Docker, Docker Compose, GitHub Actions | Containerized deployment and CI/CD |
| Export | PDF, DOCX generation | Client-ready document delivery |

---

## 9. Success Criteria & Project Completion

### When is a platform "project" considered complete?

A project within SDLC AI Orchestrator reaches completion when:

1. **Requirements are finalized** — Current requirement version approved by client
2. **All workflow artifacts are generated** — BRD, PRD, user stories, dev prompts, test cases
3. **Traceability is complete** — Every user story links to a PRD feature; every test case links to a user story
4. **Human review is done** — Stakeholders have reviewed and approved AI-generated artifacts
5. **Exports are delivered** — BRD/PRD exported and shared with client
6. **Downstream execution is complete** — Development and QA teams have used the artifacts to build and test the software
7. **Project is archived** — Status set to `archived` with full history retained

### Key performance indicators (KPIs)

| KPI | How the platform helps measure it |
|-----|-----------------------------------|
| Requirement-to-BRD time | `ai_generations.duration_ms` for BRD stage |
| Document version count | `document_versions` per project |
| Traceability coverage | Count of `traceability_links` vs. total stories |
| AI cost per project | Sum of `tokens_used` across generations |
| Team adoption | `audit_logs` action frequency per user/role |

---

## 10. Related Documentation

| Document | Contents |
|----------|----------|
| [Workflow Guide](./WORKFLOW.md) | Detailed stage-by-stage workflow, API reference, examples |
| [System Architecture](./ARCHITECTURE.md) | Technical architecture, security, scalability |
| [Database Schema](./DATABASE_SCHEMA.md) | Entity relationships and table definitions |
| [Production Deployment](./DEPLOYMENT.md) | Deployment and operations guide |
| [Project README](../README.md) | Quick start, API endpoints, testing |

---

## Quick Reference

```
┌─────────────────────────────────────────────────────────────────────┐
│  SDLC AI ORCHESTRATOR — PROJECT LIFECYCLE                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  START: Client expresses a need                                     │
│    ↓                                                                │
│  SETUP: Deploy platform, configure AI, create users                 │
│    ↓                                                                │
│  PLAN:  Create project → Upload requirements                        │
│    ↓                                                                │
│  ANALYZE: Generate BRD (auto: Requirement Analysis)               │
│    ↓                                                                │
│  DEFINE:  Generate PRD → Generate User Stories                      │
│    ↓                                                                │
│  PREPARE: Generate Dev Prompts + QA Test Cases                      │
│    ↓                                                                │
│  EXECUTE: Developers build (using prompts) + QA tests (using cases) │
│    ↓                                                                │
│  GOVERN:  Traceability review + audit + version control             │
│    ↓                                                                │
│  END:   Export artifacts → Archive project → Software delivered   │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  Core value: Faster, consistent, traceable SDLC documentation       │
│  Core principle: Each AI stage builds on the previous stage's output│
└─────────────────────────────────────────────────────────────────────┘
```

---

*Last updated: June 2026*
