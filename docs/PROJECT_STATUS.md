# Lumina Ops Dashboard — Project Status & Handover

> Official handover document for future AI agents and contributors.
> Last updated after **Frontend Polish Bonuses** (post–Phase 8).

---

## Project Overview

**Lumina Capital — AI-Assisted Financial Operations Dashboard** is a take-home assignment to build an internal financial ops tool. The system ingests transaction data from an Excel spreadsheet, computes client portfolios and P&L using weighted-average-cost accounting, detects compliance rule violations, and surfaces AI-generated portfolio health insights.

**Main goal:** Demonstrate clean three-layer backend architecture, correct financial math, responsible real-AI usage, and a working end-to-end dashboard — finishable in ~4 hours with incremental phases.

**Current architecture summary:**

```
Router  →  Service  →  Models
Schema validates/serializes at the router boundary only
```

- **Backend:** FastAPI + SQLAlchemy 2.0 + SQLite. All API endpoints implemented: health, transaction upload, clients (portfolio, violations, insights).
- **Frontend:** Complete (Phase 7 + polish bonuses). Vite + React + TypeScript dashboard with MUI, TanStack Query, React Router, duplicate-upload UX, and KPI/search/state polish.
- **AI layer:** Complete (Phase 5). Server-side health score + OpenAI/Mock insight providers.
- **Docker:** Complete (Phase 8). Full `docker compose up --build` stack with nginx `/api` proxy and SQLite volume.

**Single source of truth:** [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) defines the full blueprint — stack, file tree, API contracts, calculation formulas, violation rules, AI flow, and roadmap. This status doc reflects what is **actually built**; the architecture doc reflects what **will be built**.

---

## Stack

### Backend (implemented)

| Technology     | Status                                      |
| -------------- | ------------------------------------------- |
| FastAPI        | ✅ Running                                  |
| SQLAlchemy 2.0 | ✅ Running                                  |
| SQLite         | ✅ `backend/lumina.db`                      |
| Pydantic v2    | ✅ Schemas for upload, portfolio, violations, insights |
| Pytest         | ✅ 7 service-level tests passing            |

### Frontend (implemented)

| Technology         | Status     |
| ------------------ | ---------- |
| React + TypeScript | ✅ Phase 7 |
| Vite               | ✅ Phase 7 |
| TanStack Query     | ✅ Phase 7 |
| MUI                | ✅ Phase 7 |

### Infrastructure (implemented)

| Technology     | Status                                                        |
| -------------- | ------------------------------------------------------------- |
| Docker         | ✅ Backend + frontend `Dockerfile`s                           |
| Docker Compose | ✅ Phase 8 — full stack (`backend` + `frontend`, volume, network) |
| nginx proxy    | ✅ `frontend/nginx.conf` — `/api` → `backend:8000`          |

### AI (implemented)

| Component                | Status                              |
| ------------------------ | ----------------------------------- |
| OpenAI (primary)         | ✅ `OpenAIInsightProvider`          |
| Mock fallback            | ✅ `MockInsightProvider`            |
| Server-side health score | ✅ `scoring.compute_health_score()` |

---

## Completed Phases

### Phase 0 — Repo Skeleton

- Root files: `README.md`, `AGENT_USAGE.md`, `.env.example`, `docker-compose.yml` (placeholder).
- Backend folder structure, `requirements.txt`, backend `Dockerfile`, `tests/` package.
- Assignment sample file at `transactions_sample.xlsx`.

### Phase 1 — Backend Foundation

- FastAPI app (`app/main.py`) with startup `create_all`.
- `core/config.py` — `DATABASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL`.
- `db/base.py`, `db/session.py` — engine, `SessionLocal`, `get_db`, `check_db_connection`.
- `enums/action.py` — `ActionType` (`buy`, `sell`).
- `enums/violation.py` — `ViolationType`, `Severity`.
- `models/transaction.py` — single ORM table with CHECK constraints and composite index.
- `routers/health.py` — `GET /health`.

### Phase 2 — Transaction Ingestion

- `schemas/transaction.py` — `RowErrorOut`, `UploadReportOut`.
- `services/ingestion_service.py` — pandas/openpyxl parse, normalize, per-row validate, bulk insert, error report.
- `routers/transactions.py` — `POST /transactions/upload`.
- Column alias mapping for assignment format (`ClientId` → `client_id`, `TransactionId` → `transaction_id`).
- `python-multipart` added for file uploads.
- Enum persistence fix: `ActionType` stores values (`buy`/`sell`), not names (`BUY`/`SELL`).

### Phase 3 — Portfolio Service

- `schemas/portfolio.py` — `HoldingOut`, `PortfolioOut`, `ClientSummaryOut`, `ViolationCountsOut`.
- `services/portfolio_service.py` — WAC replay, market-price proxy, client summaries.
- `routers/clients.py` — `GET /clients`, `GET /clients/{client_id}/portfolio`.

### Phase 4 — Violations

Implemented:

- `backend/app/schemas/violation.py`
- `backend/app/services/violation_service.py`
- `GET /clients/{client_id}/violations`
- Real `violation_counts` in `GET /clients`

Rules implemented:

- `SHORT_SELLING` / `error`
- `CONCENTRATION_RISK` / `warning`
- `DAY_TRADING` / `warning`

Verified:

- C001 has one `CONCENTRATION_RISK` warning.
- C002 and C003 each have one `CONCENTRATION_RISK` warning.
- `/clients` now returns real violation counts.

### Phase 5 — AI Insights

Implemented:

- `backend/app/schemas/insight.py`
- `backend/app/services/insights/base.py`
- `backend/app/services/insights/scoring.py`
- `backend/app/services/insights/openai_provider.py`
- `backend/app/services/insights/mock_provider.py`
- `backend/app/services/insights/factory.py`
- `GET /clients/{client_id}/insights`

Verified:

- Server-side health score works.
- C001 `health_score` = 85.
- Missing `OPENAI_API_KEY` uses mock provider.
- OpenAI failure falls back to mock.
- Unknown client returns 404.
- OpenAI never calculates financial numbers or health score.

### Phase 6 — Backend Tests

Implemented:

- `backend/tests/test_portfolio.py`
- `backend/tests/test_violations.py`

Verified:

- 7 service-level tests pass.
- Weighted Average Cost test passes.
- Unrealized P&L latest-price proxy test passes.
- Short-selling detection test passes.
- Valid sequence emits no short-selling violation.
- Concentration risk detection test passes.
- Diversified portfolio emits no concentration warning.
- Day-trading warning test passes.

Pytest result: `7 passed`

### Phase 7 — Frontend

Implemented:

- Vite + React + TypeScript
- React Router
- TanStack Query
- Axios API layer
- MUI ThemeProvider
- AppShell
- UploadPage
- ClientsPage
- PortfolioPage
- HoldingsTable
- ActionCenter
- ViolationsList
- InsightPanel
- UploadErrorsTable
- Shared frontend types
- Shared formatting helpers

Verified:

- `npm install` passed
- `npm run build` passed
- Dev server starts successfully
- Frontend communicates correctly with backend through Vite proxy
- Upload endpoint works
- Clients endpoint works
- Portfolio endpoint works
- Violations endpoint works
- Insights endpoint works
- Re-upload scenario works correctly

#### Upload UX Improvement

- Duplicate-only uploads are now treated as informational rather than failures.
- Duplicate stat card is displayed instead of a red error card.
- Snackbar explains that all transactions already exist.
- `UploadErrorsTable` title changes to "Duplicate Transactions" when all rows are duplicates.
- Mixed duplicate + validation errors still use the standard error UI.

### Phase 8 — Docker Compose Finalization

Implemented:

- Full `docker-compose.yml`
- Backend service
- Frontend service
- Shared Docker bridge network
- Named SQLite volume: `lumina_data`
- Frontend nginx reverse proxy
- `frontend/nginx.conf`
- Frontend Dockerfile copies nginx config
- `.gitignore`

Verified:

- `docker compose up --build` works
- Backend starts successfully
- Frontend starts successfully
- Frontend available at `http://localhost:8080`
- Backend direct URL available at `http://localhost:8000`
- Swagger available at `http://localhost:8000/docs`
- nginx `/api` proxy works
- Upload works through Docker frontend
- Clients page works
- Portfolio page works
- Violations work
- Insights work
- SQLite data persists after container restart
- Re-upload correctly reports duplicates

### Frontend Polish Bonuses

Implemented:

- KPI summary cards on ClientsPage:
  - Total Clients
  - Total Portfolio Value
  - Total Errors
  - Total Warnings
- Client search and sorting:
  - search by `client_id`
  - sort by Client ID, Portfolio Value, Error Count, Warning Count
- Improved loading, error, and empty states:
  - ClientsPage
  - PortfolioPage
  - ActionCenter
  - UploadPage
- Health score visual indicator:
  - `LinearProgress` in InsightPanel
  - semantic colors based on score (≥75 success, 50–74 warning, <50 error)
- Product signature footer:
  - FastAPI • React • Docker • OpenAI

Verified:

- Frontend-only changes
- No backend logic modified
- Docker config unchanged
- Duplicate upload UX preserved
- Routes unchanged (`/`, `/clients`, `/clients/:id`)
- `npm run build` passed

---

## Verified Functionality

All items below were manually verified against local dev servers, Docker Compose, frontend dev proxy, and/or pytest.

| Item                              | Status | Notes                                                  |
| --------------------------------- | ------ | ------------------------------------------------------ |
| `GET /health`                     | ✅     | Returns `{"status": "ok", "db": "connected"}`          |
| DB initialization                 | ✅     | `transactions` table created on startup                |
| `POST /transactions/upload`       | ✅     | Accepts `.xlsx` multipart upload                       |
| Per-row validation                | ✅     | qty/price > 0, action enum, required fields, timestamp |
| Duplicate detection               | ✅     | In-file and DB duplicates reported per row             |
| `transactions_sample.xlsx` import | ✅     | 6 rows inserted, 0 errors                              |
| Re-upload handling                | ✅     | processed=6, inserted=0, skipped=6                     |
| Action normalization              | ✅     | `buy`/`sell` stored lowercase in DB                    |
| `PortfolioService`                | ✅     | Holdings computed per client + ISIN                    |
| Weighted Average Cost             | ✅     | Avg cost updates on buys only                          |
| Realized P&L                      | ✅     | C001 `US1234567890` → **94.0** verified by hand        |
| Unrealized P&L                    | ✅     | C001 `US1234567890` → **141.0** verified by hand       |
| Market-price proxy                | ✅     | Latest transaction price per ISIN (cross-client)       |
| `GET /clients`                    | ✅     | 3 clients with portfolio values                        |
| `GET /clients/C001/portfolio`     | ✅     | Matches architecture doc example                       |
| `GET /clients/{id}/violations`    | ✅     | Returns typed violation list per client                |
| Real `violation_counts`           | ✅     | `GET /clients` aggregates errors/warnings per client   |
| `GET /clients/{id}/insights`      | ✅     | Returns `InsightOut` with server-computed health score |
| Mock fallback                     | ✅     | Used when `OPENAI_API_KEY` is missing                  |
| OpenAI failure fallback           | ✅     | Any OpenAI error falls back to mock provider           |
| Server-side health score          | ✅     | C001 = 85 (100 − 15 concentration warning)             |
| Pytest                            | ✅     | `7 passed` — portfolio + violation business logic      |
| Frontend build                    | ✅     | `npm run build` passes (TypeScript + Vite)           |
| Frontend dev server               | ✅     | Starts on `http://localhost:5173`                      |
| Vite API proxy                    | ✅     | `/api` → backend; all endpoints reachable              |
| UploadPage                        | ✅     | File upload, stat cards, error table, snackbar         |
| ClientsPage                       | ✅     | Client table with violation chips, row navigation    |
| PortfolioPage                     | ✅     | Stat cards, Holdings + Action Center tabs              |
| Duplicate upload UX               | ✅     | Duplicate-only re-uploads show informational UI        |
| UploadErrorsTable dynamic title   | ✅     | "Duplicate Transactions" when all rows are duplicates  |
| Duplicate stat card               | ✅     | Blue "Duplicates" card replaces red "Errors" card      |
| Informational snackbar            | ✅     | Info alert when all rows already exist in database     |
| TypeScript build after UX change  | ✅     | `npm run build` passes after duplicate-upload polish   |
| Docker full stack startup         | ✅     | `docker compose up --build` starts backend + frontend  |
| nginx `/api` proxy                | ✅     | Browser `/api/*` proxied to `backend:8000/*`           |
| SQLite Docker volume persistence  | ✅     | `lumina_data` volume; data survives container restart  |
| Docker upload flow                | ✅     | Sample upload via `http://localhost:8080/api/...`      |
| Docker frontend routes            | ✅     | SPA routes (`/`, `/clients`, `/clients/:id`) return 200 |
| Backend direct Swagger URL        | ✅     | `http://localhost:8000/docs`                           |
| ClientsPage KPI summary           | ✅     | Four stat cards aggregated from `/clients` response    |
| ClientsPage search / sort         | ✅     | Frontend-only filter by `client_id`; four sort options |
| Loading / empty / error states    | ✅     | Skeleton, Alert, Paper states on key pages             |
| InsightPanel health bar           | ✅     | `LinearProgress` with semantic score colors            |
| AppShell product footer           | ✅     | `FastAPI • React • Docker • OpenAI`                    |
| Polish build verification         | ✅     | `npm run build` passed after bonus changes             |

### Verified sample output (C001 portfolio)

```json
{
  "client_id": "C001",
  "total_market_value": 4136.0,
  "total_realized_pnl": 94.0,
  "total_unrealized_pnl": 141.0,
  "holdings": [
    {
      "isin": "US1234567890",
      "quantity": 30.0,
      "average_cost": 100.5,
      "market_price": 105.2,
      "market_value": 3156.0,
      "realized_pnl": 94.0,
      "unrealized_pnl": 141.0
    }
  ]
}
```

---

## Important Architectural Decisions

| Decision                       | Rationale                                                                                                |
| ------------------------------ | -------------------------------------------------------------------------------------------------------- |
| **No Repository layer**        | Single `transactions` table; derive-on-read design. Repositories add indirection with zero benefit here. |
| **Router → Service → Models**  | Routers: HTTP only. Services: all logic + queries they own. Models: persistence.                         |
| **Persist only `Transaction`** | Holdings, portfolio, violations, and insights are computed on every read.                                |
| **Weighted Average Cost**      | Primary cost-basis method. Avg cost updated on buys; unchanged on sells.                                 |
| **FIFO deferred**              | Documented bonus only — implement only if ahead of schedule.                                             |
| **Market-price proxy**         | Latest transaction price per ISIN (max timestamp, buy or sell). No external market feed.                 |
| **Health score server-side**   | `scoring.py` computes 0–100 deterministically; never trusted from LLM output.                            |
| **OpenAI as narrator only**    | LLM receives pre-computed metrics; returns summary/observations/actions only — never numbers.            |
| **Enums for domain values**    | `ActionType`, `ViolationType`, `Severity` — no magic strings.                                            |
| **Frontend types folder**      | Shared TS interfaces in `src/types/` — no inline duplication.                                          |
| **Action Center as component** | Tab inside `PortfolioPage`, not a separate route.                                                        |

---

## Current Project Tree

Structure below reflects **files that exist today**. Items marked _(planned)_ are in `ARCHITECTURE.md` but not yet created.

```
IBI task/
├── backend/
│   ├── app/
│   │   ├── main.py                          ✅
│   │   ├── core/
│   │   │   └── config.py                    ✅
│   │   ├── db/
│   │   │   ├── base.py                      ✅
│   │   │   └── session.py                   ✅
│   │   ├── enums/
│   │   │   ├── __init__.py                  ✅
│   │   │   ├── action.py                    ✅
│   │   │   └── violation.py                 ✅
│   │   ├── models/
│   │   │   ├── __init__.py                  ✅
│   │   │   └── transaction.py               ✅
│   │   ├── schemas/
│   │   │   ├── __init__.py                  ✅
│   │   │   ├── transaction.py               ✅
│   │   │   ├── portfolio.py                 ✅
│   │   │   ├── violation.py                 ✅
│   │   │   └── insight.py                   ✅
│   │   ├── services/
│   │   │   ├── __init__.py                  ✅
│   │   │   ├── ingestion_service.py         ✅
│   │   │   ├── portfolio_service.py         ✅
│   │   │   ├── violation_service.py         ✅
│   │   │   └── insights/
│   │   │       ├── __init__.py              ✅
│   │   │       ├── base.py                  ✅
│   │   │       ├── scoring.py               ✅
│   │   │       ├── openai_provider.py       ✅
│   │   │       ├── mock_provider.py         ✅
│   │   │       └── factory.py               ✅
│   │   └── routers/
│   │       ├── __init__.py                  ✅
│   │       ├── health.py                    ✅
│   │       ├── transactions.py              ✅
│   │       └── clients.py                   ✅
│   ├── tests/
│   │   ├── __init__.py                      ✅
│   │   ├── test_portfolio.py                ✅
│   │   └── test_violations.py               ✅
│   ├── requirements.txt                     ✅
│   ├── Dockerfile                           ✅
│   ├── .env.example                         ✅
│   └── lumina.db                            ✅ (runtime, seeded from sample upload)
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts                    ✅
│   │   │   └── hooks.ts                     ✅
│   │   ├── components/
│   │   │   ├── ActionCenter.tsx             ✅
│   │   │   ├── AppShell.tsx                 ✅
│   │   │   ├── HoldingsTable.tsx            ✅
│   │   │   ├── InsightPanel.tsx             ✅
│   │   │   ├── StatCard.tsx                 ✅
│   │   │   ├── UploadErrorsTable.tsx        ✅
│   │   │   └── ViolationsList.tsx           ✅
│   │   ├── pages/
│   │   │   ├── ClientsPage.tsx              ✅
│   │   │   ├── PortfolioPage.tsx            ✅
│   │   │   └── UploadPage.tsx               ✅
│   │   ├── types/
│   │   │   ├── insights.ts                  ✅
│   │   │   ├── portfolio.ts                 ✅
│   │   │   ├── transactions.ts              ✅
│   │   │   └── violations.ts                ✅
│   │   ├── utils/
│   │   │   ├── format.ts                    ✅
│   │   │   └── uploadReport.ts              ✅
│   │   ├── App.tsx                          ✅
│   │   ├── main.tsx                         ✅
│   │   └── theme.ts                         ✅
│   ├── index.html                           ✅
│   ├── package.json                         ✅
│   ├── tsconfig.json                        ✅
│   ├── vite.config.ts                       ✅
│   ├── nginx.conf                           ✅ Docker nginx `/api` proxy + SPA fallback
│   └── Dockerfile                           ✅ multi-stage build; copies nginx.conf
├── docs/
│   ├── ARCHITECTURE.md                      ✅ single source of truth
│   └── PROJECT_STATUS.md                    ✅ this file
├── docker-compose.yml                       ✅ full stack (backend + frontend, volume, network)
├── .gitignore                               ✅
├── README.md                                ✅ full setup guide
├── AGENT_USAGE.md                           ✅ transparency log
├── .env.example                             ✅
└── transactions_sample.xlsx                 ✅ assignment sample data
```

---

## Next Step

**Final QA + README/AGENT_USAGE final review + GitHub submission.**

- End-to-end smoke test (local + Docker).
- Final review of `README.md` and `AGENT_USAGE.md` (include polish bonuses).
- Push repo; verify `docker compose up --build` for reviewers.

**Do not redesign Docker or application architecture.**

---

## Remaining Work

| Item              | Scope                                                                 |
| ----------------- | --------------------------------------------------------------------- |
| Final QA          | Local + Docker smoke test, pytest, upload/clients/portfolio flows     |
| Docs review       | Confirm README and AGENT_USAGE reflect polish bonuses and final state |
| GitHub submission | Push repo, verify reviewer setup                                      |
| Optional bonus    | FIFO portfolio service, allocation pie chart — out of scope unless requested |

---

## Instructions For Future Agents

1. **Read [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) first** — it is the single source of truth for design, contracts, and formulas.
2. **Read this file second** — it tells you what is already built and what phase to continue from.
3. **Never redesign the architecture** — follow the locked decisions (no repository, derive-on-read, WAC primary, etc.).
4. **Never add a Repository layer** — services own their queries directly.
5. **Keep routers thin** — no SQL, no math, no business logic in routers.
6. **Keep business logic inside services** — routers call one service method and return a schema.
7. **Continue only from the next unfinished step** — currently **Final QA + docs review + GitHub submission**.
8. **Keep implementation incremental** — complete one phase, verify, stop for approval before the next.
9. **Use `transactions_sample.xlsx`** for manual verification of upload and portfolio math.
10. **Do not commit secrets** — `.env` is local only; `.env.example` is the template.
11. **Do not revert duplicate-upload UX** — duplicate transactions are expected operational behavior and must be presented as informational, not as upload failures.
12. **Docker is complete and should not be redesigned** — do not change the two-service compose layout, volume mount, or networking model.
13. **Frontend-to-backend communication in Docker intentionally uses nginx `/api` reverse proxy** — the browser calls same-origin `/api/*`; nginx forwards to `backend:8000`.
14. **Do not replace the nginx proxy with browser calls to Docker service names** (e.g. `http://backend:8000`) — browsers cannot resolve internal Docker DNS.

### Local dev quick start

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
# → http://localhost:5173  (proxies /api → backend :8000)
```

Upload sample: `POST /transactions/upload` with `transactions_sample.xlsx`.
Swagger UI: `http://localhost:8000/docs`.
Run tests: `pytest` from `backend/`.

### Docker quick start

```bash
# From project root (optional: set OPENAI_API_KEY in .env)
docker compose up --build
# → Frontend: http://localhost:8080  (API via /api nginx proxy)
# → Backend:  http://localhost:8000  (Swagger: /docs)
```

SQLite persists in the `lumina_data` Docker volume at `/data/lumina.db` inside the backend container.

---

## Known Deviations From Architecture (intentional)

| Item                               | Notes                                                                |
| ---------------------------------- | -------------------------------------------------------------------- |
| `python-multipart` in requirements | Required by FastAPI for file uploads; not listed in architecture     |
| Column aliases in ingestion        | Maps `ClientId`/`TransactionId` from assignment sample to snake_case |
| Day-trading unit test              | 5th test beyond architecture's 4 — covers rule not in sample data  |
| `src/utils/format.ts`              | Shared currency/P&L formatting helpers; not in architecture tree     |
| `src/utils/uploadReport.ts`        | Duplicate-only upload detection for informational upload UX          |
| `VITE_PROXY_TARGET` in vite.config | Optional dev override when port 8000 is occupied                   |
| Duplicate-upload informational UX  | Frontend-only; backend still returns duplicates in `errors` array    |

---

## AI Agent Context

Current implementation strategy:

- Small incremental phases
- No architecture redesign
- One phase at a time
- Verify before continuing
- docs/ARCHITECTURE.md is authoritative
- PROJECT_STATUS.md reflects actual implementation status
- Backend complete through Phase 6; frontend complete through Phase 7 + polish bonuses; Docker complete through Phase 8; next is Final QA + docs review + GitHub submission
