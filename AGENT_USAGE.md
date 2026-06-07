# AI-Assisted Development Report

## Overview

This project was built with intentional use of AI coding assistants, in line with the assignment's expectation of transparent, responsible AI-assisted engineering. AI tools accelerated implementation across backend, frontend, infrastructure, testing, and documentation, while the developer retained ownership of architectural decisions, implementation strategy, verification, testing, and final code quality.

Every significant design choice—including the Router → Service → Models pattern, weighted-average-cost accounting, violation rules, server-side health scoring, and Docker networking—was defined in `docs/ARCHITECTURE.md`, reviewed before implementation, and tracked phase-by-phase in `docs/PROJECT_STATUS.md`.

AI output was consistently treated as a draft requiring engineering review rather than as a finished deliverable.

---

# AI Tools Used

| Tool                                    | Role                                                                                                                                                                                                                                                                                                             |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Claude Opus 4.8**                     | Used during the planning phase to design the overall architecture, evaluate implementation trade-offs, define the phased roadmap, refine API contracts, determine project structure, and validate technical decisions before any code was written. It served as the primary architecture and planning assistant. |
| **Cursor Composer**                     | Primary AI-assisted development environment used to execute the implementation plan through incremental phases, coordinate multi-file code generation, terminal execution, verification workflows, and project documentation updates.                                                                            |
| **Claude Sonnet (via Cursor Composer)** | Primary implementation model used for backend services, frontend components, Docker configuration, pytest tests, and iterative implementation work following the approved architecture.                                                                                                                          |
| **ChatGPT**                             | Used as an independent reviewer for architecture discussions, UX improvements, implementation reviews, QA planning, documentation refinement, and overall project guidance throughout development.                                                                                                               |
| **OpenAI API (`gpt-4o-mini`)**          | Application feature only. Generates portfolio insight narratives (summary, risk observations, suggested actions). It is intentionally **not** responsible for computing financial figures or health scores.                                                                                                      |

Different AI models were intentionally selected based on their respective strengths: **Opus 4.8** for architecture and planning, **Sonnet** for iterative implementation, and **ChatGPT** as an independent reviewer for architecture, UX, documentation, and quality assurance.

---

# Development Workflow

The project followed a structured AI-assisted engineering workflow.

1. **Architecture planning** — The solution architecture was designed and iteratively refined using **Claude Opus 4.8**, focusing on clean architecture, implementation trade-offs, project structure, API design, AI orchestration, and delivery strategy before any implementation work began.

2. **Architecture lock** — The approved architecture was documented in `docs/ARCHITECTURE.md` and became the single source of truth for all implementation work.

3. **Incremental implementation** — Cursor Composer (using Claude Sonnet) assisted with implementation by generating candidate code changes in small, reviewable phases that followed the locked architecture.

4. **Human review and approval** — Every implementation phase was manually reviewed, validated, and approved before proceeding to the next phase.

5. **Verification** — Backend testing, manual financial calculation verification, frontend QA, Docker validation, and documentation updates were performed continuously throughout development.

This separation between planning (Opus 4.8), implementation (Composer/Sonnet), and verification (human review and testing) helped maintain architectural consistency while benefiting from AI-assisted development.

---

# AI-Generated vs Manual Work

## AI assisted with

- Backend routers, services, schemas, enums, models, insight providers, and pytest tests.
- Frontend pages, reusable components, API hooks, shared types, and UI scaffolding.
- Boilerplate generation including Dockerfiles, `docker-compose.yml`, `nginx.conf`, `.gitignore`, and project skeleton files.
- Early architecture discussions and trade-off exploration before architecture approval.
- Implementation suggestions such as Excel column alias mapping, mock-provider fallback strategy, Vite proxy configuration, and nginx reverse proxy design.
- Documentation drafting including `PROJECT_STATUS.md` updates and this report.

## Human responsibilities

- Final architecture approval.
- Selection of design patterns and project structure.
- Weighted Average Cost implementation strategy.
- Violation definitions and business rules.
- Health score algorithm.
- Docker service layout and networking decisions.
- Phase boundaries and implementation sequencing.
- Reviewing generated code for correctness and scope.
- Debugging implementation issues.
- Running automated tests and manual QA.
- Manual verification of financial calculations.
- UX decisions including duplicate-upload behavior and Action Center presentation.
- Final acceptance of every implementation phase.

---

# AI-Generated Issues and Corrections

The issues below were real, relatively minor, and identified through engineering review or manual testing.

## Enum serialization mismatch (Phase 2)

Initial AI-generated ingestion persisted `ActionType` enum names (`BUY`, `SELL`) instead of enum values (`buy`, `sell`). Portfolio replay and validation expect lowercase values.

The issue was detected during inspection of persisted sample data and corrected by ensuring normalization and persistence use the enum value.

---

## Assignment spreadsheet column names (Phase 2)

The provided spreadsheet uses `ClientId` and `TransactionId` rather than snake_case field names.

Initial ingestion failed during column lookup.

The issue was identified during the first sample upload and resolved by introducing explicit column alias mapping inside `IngestionService`.

---

## Duplicate upload UX (Phase 7)

The initial frontend implementation treated a duplicate re-upload as a failure, displaying red error cards and error snackbars despite the backend correctly reporting:

- inserted: 0
- skipped: 6

Manual QA identified that this behavior could confuse operations users.

The frontend was updated to recognize duplicate-only uploads and present them as informational, while preserving normal error handling for genuine validation failures.

---

## Docker frontend/backend communication (Phase 8)

An early Docker approach assumed the browser could directly access `http://backend:8000`.

Browsers cannot resolve Docker internal service names.

The solution was updated to use `VITE_API_URL=/api` together with an nginx reverse proxy:

`/api/* → http://backend:8000/*`

This mirrors the local Vite development proxy while remaining production-safe.

---

## Architecture refinements (Planning)

During architecture planning, AI suggested optional abstractions including:

- Repository pattern
- Redux
- Alembic migrations

After review, these were intentionally rejected because they would add unnecessary complexity to a derive-on-read, single-table assignment.

The simplified architecture was documented as a deliberate design decision.

---

# Verification Process

Every implementation phase included explicit verification before moving forward.

AI-generated code was never accepted without review.

| Phase              | Verification                                                                                      |
| ------------------ | ------------------------------------------------------------------------------------------------- |
| Backend foundation | `GET /health`, database initialization on startup                                                 |
| Ingestion          | Sample `.xlsx` upload, row validation, duplicate detection                                        |
| Portfolio          | Manual Weighted Average Cost verification and realized/unrealized P&L validation                  |
| Violations         | Per-client violations and aggregated `violation_counts` verification                              |
| AI Insights        | Health score verification and mock-provider fallback                                              |
| Tests              | `pytest` (7 passing service-level tests)                                                          |
| Frontend           | `npm run build`, Vite proxy validation, page navigation and API integration                       |
| Docker             | `docker compose up --build`, nginx reverse proxy, volume persistence, duplicate upload validation |

Manual calculation checks were used for the highest-risk business logic (portfolio accounting and P&L).

Automated tests validate these calculations independently.

Docker validation confirmed the complete production execution path rather than only local development.

---

# Responsible AI Usage

AI accelerated implementation but did not replace engineering judgment.

- **Financial calculations are deterministic.** Portfolio holdings, P&L calculations, and violation detection are implemented entirely in Python service logic with no LLM involvement.
- **Health score is computed server-side.** `scoring.py` derives the score from deterministic business rules and never relies on model output.
- **OpenAI generates narrative only.** The model receives precomputed portfolio data, violations, and health score, returning only summary text, risk observations, and suggested actions.
- **Graceful degradation.** Missing API keys or provider failures automatically fall back to `MockInsightProvider`.
- **Transparency.** This report, together with `ARCHITECTURE.md` and `PROJECT_STATUS.md`, documents both AI assistance and human engineering decisions throughout development.

---

# Conclusion

AI tools were intentionally selected according to their strengths:

- **Claude Opus 4.8** for architecture and planning.
- **Cursor Composer / Claude Sonnet** for iterative implementation.
- **ChatGPT** for independent review, UX refinement, documentation review, and quality assurance discussions.

Rather than replacing engineering judgment, this combination accelerated implementation while preserving deterministic business logic, verification, testing, and final human ownership of the solution.

---

# Lessons Learned

Using AI in a structured, phase-driven workflow significantly accelerated implementation while maintaining engineering quality.

The most effective pattern proved to be:

- Define architecture first.
- Lock the architecture before coding.
- Implement incrementally.
- Verify every phase.
- Never trust generated code without engineering review.

The project demonstrated that AI-assisted development is most effective when combined with explicit architectural planning, incremental delivery, deterministic business logic, and continuous human verification.

Rather than replacing software engineering practices, AI served as a productivity multiplier within a disciplined engineering workflow.
