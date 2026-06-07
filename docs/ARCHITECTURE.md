# Lumina Ops Dashboard — Architecture Reference

> Final revised architecture incorporating all structural refinements.
> No code is produced here — this is the blueprint.

---

## Table of Contents

1. [Stack Decisions](#1-stack-decisions)
2. [Complete Project Tree](#2-complete-project-tree)
3. [File Responsibilities](#3-file-responsibilities)
4. [Architecture Diagram](#4-architecture-diagram)
5. [API Contracts](#5-api-contracts)
6. [AI Provider Flow](#6-ai-provider-flow)
7. [Portfolio Calculations](#7-portfolio-calculations)
8. [Violation Rules](#8-violation-rules)
9. [Health Score Formula](#9-health-score-formula)
10. [Implementation Roadmap](#10-implementation-roadmap)

---

## 1. Stack Decisions

### Backend (locked)

| Layer | Choice | Rationale |
|---|---|---|
| API framework | **FastAPI** | Pydantic v2 first-class, auto Swagger at `/docs`, full type hints |
| ORM | **SQLAlchemy 2.0** | Industry-standard, typed declarative, pairs cleanly with Pydantic |
| Database | **SQLite** | Assignment-preferred, zero-config, `.db` file ships in submission |
| Schemas | **Pydantic v2** | Request/response DTOs + per-row ingestion validation |
| Tests | **Pytest** | 4 business-logic unit tests targeting highest-graded calculations |

### Frontend (locked)

| Layer | Choice | Rationale |
|---|---|---|
| Scaffold | **Vite + React + TypeScript** | Fastest dev loop, no SSR overhead |
| Server state | **TanStack Query** | Caching, loading/error states, refetch-after-upload — no Redux needed |
| UI library | **Material UI (MUI)** | Enterprise/financial console aesthetic out of the box |

### Infrastructure (locked)

- **Docker + Docker Compose** — two services (`backend`, `frontend`), SQLite volume, `OPENAI_API_KEY` passthrough, one-command `docker compose up`.

### Architecture pattern (locked)

**Router → Service → Models** (no Repository layer).

- The data model is one table. A repository over a single `Transaction` table is ceremony, not architecture.
- All data is derived on read — small dataset, zero derived-state drift risk.
- Senior signal: knowing _when not_ to add a layer is itself a maturity signal.

```
Router  ──calls one method──►  Service  ──queries/writes──►  Models
Schema  ─ ─validates request / serializes response ─ ─►  Router
Service ─ ─returns domain objects ─ ─►  Schema
```

Rule: **routers contain no SQL and no math; services contain no `Request`/`Response` objects.**

---

## 2. Complete Project Tree

```
IBI task/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── enums/
│   │   │   ├── __init__.py
│   │   │   ├── action.py
│   │   │   └── violation.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── transaction.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── transaction.py
│   │   │   ├── portfolio.py
│   │   │   ├── violation.py
│   │   │   └── insight.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── portfolio_service.py
│   │   │   ├── violation_service.py
│   │   │   └── insights/
│   │   │       ├── __init__.py
│   │   │       ├── base.py
│   │   │       ├── scoring.py
│   │   │       ├── openai_provider.py
│   │   │       ├── mock_provider.py
│   │   │       └── factory.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── health.py
│   │       ├── transactions.py
│   │       └── clients.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_portfolio.py
│   │   └── test_violations.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   └── hooks.ts
│   │   ├── types/
│   │   │   ├── portfolio.ts
│   │   │   ├── violations.ts
│   │   │   ├── insights.ts
│   │   │   └── transactions.ts
│   │   ├── components/
│   │   │   ├── AppShell.tsx
│   │   │   ├── StatCard.tsx
│   │   │   ├── HoldingsTable.tsx
│   │   │   ├── ViolationsList.tsx
│   │   │   ├── InsightPanel.tsx
│   │   │   ├── ActionCenter.tsx
│   │   │   └── UploadErrorsTable.tsx
│   │   ├── pages/
│   │   │   ├── UploadPage.tsx
│   │   │   ├── ClientsPage.tsx
│   │   │   └── PortfolioPage.tsx
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── theme.ts
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docs/
│   └── ARCHITECTURE.md
├── docker-compose.yml
├── README.md
├── AGENT_USAGE.md
└── .env.example
```

**Total: ~50 files**

---

## 3. File Responsibilities

### Root

| File | Responsibility |
|---|---|
| `docker-compose.yml` | Defines `backend` and `frontend` services; mounts SQLite volume; passes `OPENAI_API_KEY` from host env. One-command `docker compose up`. |
| `README.md` | Setup guide, stack choices, and all documented assumptions: WAC method, market-price proxy (latest transaction price), day-trading pair definition, action normalization, health score formula, FIFO as documented bonus. |
| `AGENT_USAGE.md` | Transparency log: tools used, what was AI-generated vs hand-written, AI mistakes caught, verification steps taken. |
| `.env.example` | Template listing `OPENAI_API_KEY=` and `DATABASE_URL=sqlite:///./lumina.db`. Safe to commit. |

---

### Backend — `app/`

| File | Responsibility |
|---|---|
| `main.py` | Creates the `FastAPI` app, registers all routers with prefixes, and runs `Base.metadata.create_all(bind=engine)` inside `@app.on_event("startup")`. Single entry point. |

#### `app/core/`

| File | Responsibility |
|---|---|
| `config.py` | Pydantic `BaseSettings` reading `DATABASE_URL`, `OPENAI_API_KEY` (optional), and `OPENAI_MODEL` (default `"gpt-4o-mini"`). Exported as a singleton `settings` instance. No `os.getenv` calls elsewhere. |

#### `app/db/`

| File | Responsibility |
|---|---|
| `base.py` | Declares `Base = DeclarativeBase()`. Shared by all ORM models to prevent metadata fragmentation. |
| `session.py` | Creates `engine` (SQLite, `check_same_thread=False`) and `SessionLocal`. Exposes `get_db` as a FastAPI `Depends` generator that opens and closes a session per request. |

#### `app/enums/`

| File | Responsibility |
|---|---|
| `__init__.py` | Re-exports `ActionType`, `ViolationType`, `Severity` so callers can do `from app.enums import ActionType`. |
| `action.py` | `ActionType(str, Enum)` with members `BUY = "buy"` and `SELL = "sell"`. Used in the `Transaction` model column, `IngestionService` normalization, and validation. Eliminates bare string `"buy"`/`"sell"` everywhere. |
| `violation.py` | `ViolationType(str, Enum)` with `SHORT_SELLING`, `CONCENTRATION_RISK`, `DAY_TRADING`. `Severity(str, Enum)` with `ERROR`, `WARNING`. Used in `ViolationService`, `ViolationOut` schema, and `scoring.py`. |

#### `app/models/`

| File | Responsibility |
|---|---|
| `__init__.py` | Re-exports `Transaction` for clean imports. |
| `transaction.py` | The single ORM model. Columns: `id`, `transaction_id` (unique), `client_id`, `isin`, `action` (uses `ActionType`), `quantity`, `price`, `timestamp`. Composite index on `(client_id, isin, timestamp)`. |

#### `app/schemas/`

Pydantic v2 DTOs — used **only** at router boundaries. Schemas import enums directly.

| File | Responsibility |
|---|---|
| `__init__.py` | Re-exports all schema classes. |
| `transaction.py` | `RowErrorOut` (row, transaction_id, reason). `UploadReportOut` (processed, inserted, skipped, errors). |
| `portfolio.py` | `HoldingOut` (isin, quantity, average_cost, market_price, market_value, realized_pnl, unrealized_pnl). `PortfolioOut` (client_id, totals, holdings list). `ClientSummaryOut` (client_id, portfolio_value, holdings_count, violation_counts dict). |
| `violation.py` | `ViolationOut` (type: `ViolationType`, severity: `Severity`, optional isin, message, optional details). Both enum fields imported from `app.enums`. |
| `insight.py` | `InsightOut` (client_id, provider: `"openai"\|"mock"`, health_score: int, summary: str, risk_observations: list[str], suggested_actions: list[str]). `health_score` is always an integer — never a string or None. |

#### `app/services/`

| File | Responsibility |
|---|---|
| `__init__.py` | Empty package marker. |
| `ingestion_service.py` | `IngestionService.process_upload(file, db)`: pandas + openpyxl parse; strips whitespace and lowercases `action` column; validates each row against `ActionType` enum (qty > 0, price > 0, action is a valid `ActionType`); checks DB for duplicate `transaction_id`; bulk-inserts valid rows; returns `UploadReportOut`-compatible dict. |
| `portfolio_service.py` | `PortfolioService.get_holdings(client_id, db) -> list[HoldingOut]`: fetches transactions ordered by timestamp; single-pass replay computing quantity, weighted average cost (updated on buy only), realized P&L (on sell), unrealized P&L (market_price proxy = latest transaction price per ISIN). `get_all_clients(db) -> list[ClientSummaryOut]`: aggregates per-client summaries. |
| `violation_service.py` | `ViolationService.get_violations(client_id, db) -> list[ViolationOut]`: runs all three rules using `ViolationType` and `Severity` enums — short-selling (running-qty replay per ISIN), concentration risk (market_value/total > 50%), day trading (rolling 24h min(buys, sells) > 3). Returns typed `ViolationOut` objects. |

#### `app/services/insights/`

| File | Responsibility |
|---|---|
| `__init__.py` | Empty package marker. |
| `base.py` | `InsightProvider` ABC. Abstract method signature: `generate(portfolio: PortfolioOut, violations: list[ViolationOut], health_score: int) -> InsightOut`. The `health_score` parameter is explicit — providers receive it, not compute it. |
| `scoring.py` | `compute_health_score(violations: list[ViolationOut], portfolio: PortfolioOut) -> int`: pure function, no I/O. Deterministic formula starting at 100, deducting points per violation type and P&L signal, clamped to [0, 100]. Fully testable in isolation. |
| `openai_provider.py` | `OpenAIInsightProvider.generate(portfolio, violations, health_score)`: builds a compact JSON user prompt containing holdings, violation list, and the pre-computed `health_score`. System prompt instructs the model to act as a narrator only. Requests `response_format={"type":"json_object"}` and `temperature=0`. Deserializes only `summary`, `risk_observations`, `suggested_actions` from the response — `health_score` is injected server-side, never trusted from model output. Returns `InsightOut` with `provider="openai"`. |
| `mock_provider.py` | `MockInsightProvider.generate(portfolio, violations, health_score)`: same signature. Derives `summary`, `risk_observations`, and `suggested_actions` deterministically from the passed-in data. Returns `InsightOut` with `provider="mock"`. No external calls. |
| `factory.py` | `get_provider() -> InsightProvider`: returns `OpenAIInsightProvider` if `settings.OPENAI_API_KEY` is set, else `MockInsightProvider`. Also used as an error-fallback wrapper — any exception from `OpenAIInsightProvider.generate` triggers an automatic retry through `MockInsightProvider`. |

#### `app/routers/`

Thin HTTP adapters only. No SQL, no math.

| File | Responsibility |
|---|---|
| `__init__.py` | Empty package marker. |
| `health.py` | `GET /health` → `{"status": "ok", "db": "connected"}`. Used by Docker healthcheck. |
| `transactions.py` | `POST /transactions/upload` → delegates to `IngestionService`, returns `UploadReportOut`. |
| `clients.py` | `GET /clients`, `GET /clients/{client_id}/portfolio`, `GET /clients/{client_id}/violations`, `GET /clients/{client_id}/insights`. The insights endpoint calls `PortfolioService` → `ViolationService` → `scoring.compute_health_score()` → `get_provider().generate(...)` in sequence, then assembles `InsightOut`. No math or AI logic lives here. |

#### `tests/`

| File | Responsibility |
|---|---|
| `__init__.py` | Empty package marker. |
| `test_portfolio.py` | Test 1: Multi-price buys then partial sell → assert exact weighted average cost and remaining quantity. Test 2: Realized P&L `(sell_price − avg_cost) × sell_qty` accumulation + unrealized P&L using latest-price proxy. |
| `test_violations.py` | Test 3: A sell exceeding held quantity → exactly one `ViolationType.SHORT_SELLING` error; valid sequence → zero violations. Test 4: Single-ISIN portfolio → `ViolationType.CONCENTRATION_RISK` warning; diversified portfolio under 50% → none. |

#### Backend root files

| File | Responsibility |
|---|---|
| `requirements.txt` | Pinned dependencies: `fastapi`, `uvicorn[standard]`, `sqlalchemy>=2.0`, `pydantic>=2.0`, `pydantic-settings`, `pandas`, `openpyxl`, `openai`, `pytest`, `httpx`. |
| `Dockerfile` | Installs requirements, copies `app/`, exposes port 8000, runs `uvicorn app.main:app --host 0.0.0.0`. |
| `.env.example` | Backend-side env template. |

---

### Frontend — `src/types/`

Single source of truth for all shared TypeScript interfaces. Every `api/`, `components/`, and `pages/` file imports from here — never redeclares inline.

| File | Responsibility |
|---|---|
| `portfolio.ts` | `Holding`, `Portfolio`, `ClientSummary`, `ViolationCounts` interfaces. Matches `PortfolioOut`, `HoldingOut`, `ClientSummaryOut` backend schemas exactly. |
| `violations.ts` | `Violation` interface with typed `type` (`"SHORT_SELLING" \| "CONCENTRATION_RISK" \| "DAY_TRADING"`) and `severity` (`"error" \| "warning"`) fields. |
| `insights.ts` | `Insight` interface: `client_id`, `provider`, `health_score: number`, `summary`, `risk_observations: string[]`, `suggested_actions: string[]`. |
| `transactions.ts` | `UploadReport`, `RowError` interfaces matching `UploadReportOut` / `RowErrorOut`. |

### `src/api/`

| File | Responsibility |
|---|---|
| `client.ts` | Axios instance with `baseURL` from `VITE_API_URL` env var. Typed async functions: `uploadTransactions(file: File): Promise<UploadReport>`, `getClients(): Promise<ClientSummary[]>`, `getPortfolio(id): Promise<Portfolio>`, `getViolations(id): Promise<Violation[]>`, `getInsights(id): Promise<Insight>`. All return types imported from `types/`. |
| `hooks.ts` | TanStack Query hooks: `useClients()`, `usePortfolio(clientId)`, `useViolations(clientId)`, `useInsights(clientId)`, `useUploadMutation()` (invalidates `["clients"]` query key on success). Components never call `client.ts` directly. |

### `src/components/`

| File | Responsibility |
|---|---|
| `AppShell.tsx` | MUI `AppBar` + side `Drawer` with nav items (Upload `/`, Clients `/clients`). Wraps all pages. Handles mobile responsive collapse. |
| `StatCard.tsx` | Generic MUI `Card`: label, large value, optional color signal (green/red). |
| `HoldingsTable.tsx` | MUI `Table` of holdings: ISIN, quantity, average cost, market price, market value, realized/unrealized P&L. P&L cells conditionally colored green (positive) / red (negative). Accepts `Holding[]`. |
| `ViolationsList.tsx` | Maps `Violation[]` to MUI `Alert` components by severity. Empty state renders a green "No violations found" alert. |
| `InsightPanel.tsx` | MUI `Card` with a health-score `Chip` (≥75 green, 50–74 amber, <50 red), summary paragraph, risk observations list, suggested actions list, and provider caption (`"AI generated · openai"` or `"AI generated · mock"`). Accepts `Insight`. |
| `ActionCenter.tsx` | Composes `ViolationsList` and `InsightPanel` side-by-side (MUI `Grid`). Accepts `clientId: string`, internally calls `useViolations(clientId)` and `useInsights(clientId)`. Handles loading/error states with `Skeleton`/`Alert`. The only component that fetches both violations and insights. |
| `UploadErrorsTable.tsx` | MUI `Table` of row-level upload errors (row #, transaction_id, reason). Hidden when `errors` array is empty. |

### `src/pages/`

| File | Responsibility |
|---|---|
| `UploadPage.tsx` | Route `/`. File input → `useUploadMutation`. On success: four `StatCard`s (processed, inserted, skipped, error count) + `UploadErrorsTable`. MUI `Snackbar` for feedback. |
| `ClientsPage.tsx` | Route `/clients`. Calls `useClients()`. MUI `Table` with portfolio value, holdings count, and violation `Chip` badges. Row click navigates to `/clients/:id`. |
| `PortfolioPage.tsx` | Route `/clients/:id`. Calls `usePortfolio(id)`. Renders totals `StatCard`s, then MUI `Tabs` with two panels: **"Holdings"** (renders `HoldingsTable`) and **"Action Center"** (renders `ActionCenter`). Tab state is local — no routing. |

### Frontend root files

| File | Responsibility |
|---|---|
| `App.tsx` | React Router `<Routes>`: `/` → `UploadPage`, `/clients` → `ClientsPage`, `/clients/:id` → `PortfolioPage`. Wraps in `AppShell` and MUI `ThemeProvider`. |
| `main.tsx` | Vite entry. Mounts `<App>` into `#root` inside `QueryClientProvider`. |
| `theme.ts` | `createTheme` — dense financial console palette: dark navy/slate primary, MUI default semantic colors for error/warning. |
| `index.html` | Vite HTML entry with `<div id="root">`. |
| `package.json` | Dependencies: `react`, `react-dom`, `react-router-dom`, `@mui/material`, `@emotion/react`, `@emotion/styled`, `@mui/icons-material`, `@tanstack/react-query`, `axios`. Dev: `vite`, `@vitejs/plugin-react`, `typescript`. |
| `tsconfig.json` | Strict mode, `"moduleResolution": "bundler"`, path alias `@/*` → `src/*`. |
| `vite.config.ts` | React plugin. Dev proxy: `/api → http://localhost:8000`. `VITE_API_URL` env var for production. |
| `Dockerfile` | Stage 1: `node:20-alpine` → `npm ci && npm run build`. Stage 2: `nginx:alpine` serves `dist/` on port 80. |

---

## 4. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│  Browser                                                            │
│                                                                     │
│  ┌──────────────┐   ┌─────────────┐   ┌──────────────────────────┐ │
│  │  UploadPage  │   │ ClientsPage │   │      PortfolioPage       │ │
│  │              │   │             │   │  ┌────────┬────────────┐  │ │
│  │ UploadErrors │   │  Clients    │   │  │Holdings│ActionCenter│  │ │
│  │   Table      │   │   Table     │   │  │ Table  │ (tab panel)│  │ │
│  └──────┬───────┘   └──────┬──────┘   │  └──┬─────┴──┬─────────┘  │ │
│         │                  │          └─────│────────│────────────┘ │
│  ───────┼──────────────────┼───────────────┼────────┼──────────────│
│  src/api/hooks.ts (TanStack Query)          │        │              │
│                                             │        │              │
│  useUploadMutation   useClients()   usePortfolio  useViolations     │
│                                                   useInsights       │
│  ───────────────────────────────────────────────────────────────── │
│  src/api/client.ts  (typed axios — all return types from src/types/)│
└─────────────────────────────────────────────────────────────────────┘
                         HTTP / JSON
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│  FastAPI Backend                                                    │
│                                                                     │
│  Routers  (HTTP only — no SQL, no math)                             │
│  ┌──────────────────┐  ┌──────────────────────────────────────────┐│
│  │ /transactions    │  │              /clients/...                ││
│  │  POST /upload    │  │  GET /clients                            ││
│  └────────┬─────────┘  │  GET /:id/portfolio                      ││
│           │            │  GET /:id/violations                     ││
│           │            │  GET /:id/insights                       ││
│           │            └──────────────────┬───────────────────────┘│
│           │                               │                        │
│  ─────────┼───────────────────────────────┼────────────────────────│
│  Services (all business logic)            │                        │
│           │          ┌────────────────────┼──────────────────────┐ │
│           ▼          ▼          ▼         ▼                      │ │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐  ┌─────────────────────┐│ │
│  │Ingestion │ │Portfolio │ │Violation │  │     insights/       ││ │
│  │ Service  │ │ Service  │ │ Service  │  │                     ││ │
│  │          │ │          │ │(enums)   │  │  scoring.py         ││ │
│  │normalize │ │WAC P&L   │ │SHORT_    │  │  compute_health_    ││ │
│  │validate  │ │holdings  │ │SELLING   │  │  score()            ││ │
│  │bulk inser│ │summaries │ │CONC_RISK │  │                     ││ │
│  └────┬─────┘ └────┬─────┘ │DAY_TRAD  │  │  factory.py         ││ │
│       │            │       └──────────┘  │  ├─ OpenAIProvider   ││ │
│       │            │                     │  └─ MockProvider     ││ │
│       │            │                     └─────────────────────┘│ │
│  ─────┼────────────┼───────────────────────────────────────────── │
│  Models / DB        │                                              │
│       ▼             ▼                                              │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Transaction  (SQLAlchemy 2.0 ORM)                           │  │
│  │  SQLite  lumina.db  (Docker volume)                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │ (only if OPENAI_API_KEY set)
                                    ▼
                           ┌─────────────────┐
                           │  OpenAI API     │
                           │  gpt-4o-mini    │
                           │  JSON mode      │
                           │  temperature=0  │
                           │                 │
                           │  Returns ONLY:  │
                           │  • summary      │
                           │  • risk_obs.    │
                           │  • actions      │
                           └─────────────────┘
```

---

## 5. API Contracts

### `POST /transactions/upload`

- **Request:** `multipart/form-data`, field `file` (`.xlsx`)
- **Response:**

```json
{
  "processed": 12,
  "inserted": 10,
  "skipped": 2,
  "errors": [
    { "row": 4, "transaction_id": "T1005", "reason": "Quantity must be > 0" },
    { "row": 7, "transaction_id": "T1002", "reason": "Duplicate transaction_id" }
  ]
}
```

### `GET /clients`

```json
[
  {
    "client_id": "C001",
    "portfolio_value": 4250.0,
    "holdings_count": 1,
    "violation_counts": { "error": 1, "warning": 1 }
  }
]
```

### `GET /clients/{client_id}/portfolio`

```json
{
  "client_id": "C001",
  "total_market_value": 4250.0,
  "total_realized_pnl": 94.0,
  "total_unrealized_pnl": 141.0,
  "holdings": [
    {
      "isin": "US1234567890",
      "quantity": 30,
      "average_cost": 100.5,
      "market_price": 105.2,
      "market_value": 3156.0,
      "realized_pnl": 94.0,
      "unrealized_pnl": 141.0
    }
  ]
}
```

### `GET /clients/{client_id}/violations`

```json
[
  {
    "type": "SHORT_SELLING",
    "severity": "error",
    "isin": "US1234567890",
    "message": "Sell of 40 exceeds held quantity 30 on 2023-11-08."
  },
  {
    "type": "CONCENTRATION_RISK",
    "severity": "warning",
    "isin": "US1234567890",
    "message": "US1234567890 is 100% of portfolio value (> 50%)."
  }
]
```

### `GET /clients/{client_id}/insights`

`health_score` is **always** a server-computed integer in `[0, 100]`. If `provider` is `"openai"`, any `health_score` returned by the model is discarded and replaced with the server value.

```json
{
  "client_id": "C001",
  "provider": "openai",
  "health_score": 60,
  "summary": "Portfolio carries one short-selling error and full concentration in a single ISIN...",
  "risk_observations": [
    "100% concentration in US1234567890",
    "1 short-selling error detected"
  ],
  "suggested_actions": [
    "Diversify across multiple ISINs",
    "Review the flagged sell for settlement risk"
  ]
}
```

### `GET /health`

```json
{ "status": "ok", "db": "connected" }
```

---

## 6. AI Provider Flow

```
GET /clients/{id}/insights
          │
          ├─► PortfolioService.get_holdings(id, db)
          │         └─► PortfolioOut
          │
          ├─► ViolationService.get_violations(id, db)
          │         └─► list[ViolationOut]
          │
          ├─► scoring.compute_health_score(violations, portfolio)
          │         └─► int (0–100)   ← SERVER-SIDE, always deterministic
          │
          ├─► factory.get_provider()
          │         ├─ OPENAI_API_KEY set?  ──yes──► OpenAIInsightProvider
          │         └─ not set?             ──no───► MockInsightProvider
          │
          ▼
  provider.generate(portfolio, violations, health_score)
          │
          ├─[OpenAI path]──────────────────────────────────────────────┐
          │   System: "You are a financial ops risk analyst.            │
          │            Use only the data provided.                      │
          │            Never invent numbers. Be concise and factual."   │
          │                                                             │
          │   User:   { holdings, violations, health_score: 60 }       │
          │                                                             │
          │   Output contract:                                          │
          │   "Return JSON with keys:                                   │
          │    summary (2–3 sentences),                                 │
          │    risk_observations (string[]),                            │
          │    suggested_actions (string[]).                            │
          │    Do NOT include health_score in your response."           │
          │                                                             │
          │   On success: extract summary / risk_obs / actions          │
          │   On any error / timeout: fall back to MockInsightProvider  │
          └─────────────────────────────────────────────────────────────┤
          │                                                             │
          ├─[Mock path]────────────────────────────────────────────────┤
          │   Templates summary / observations / actions from:          │
          │   • violation counts and types                              │
          │   • portfolio concentration %                               │
          │   • realized / unrealized P&L sign                          │
          └─────────────────────────────────────────────────────────────┘
                    │
                    ▼
          InsightOut {
            client_id,
            provider: "openai" | "mock",
            health_score: <server-computed int>,   ← injected here, never from LLM
            summary,
            risk_observations,
            suggested_actions
          }
```

---

## 7. Portfolio Calculations

Method: **Weighted Average Cost (primary)**. FIFO is a documented bonus only.

Process each `client_id + isin` group sorted by timestamp in a single pass:

| Calculation | Formula |
|---|---|
| **Current quantity** | `Σ buy_qty − Σ sell_qty` |
| **Average cost** (on buy) | `(avg_cost × qty + price × buy_qty) / (qty + buy_qty)` |
| **Average cost** (on sell) | Unchanged |
| **Realized P&L** (on sell) | `(sell_price − avg_cost) × sell_qty`, accumulated |
| **Market price proxy** | Latest transaction price for the ISIN across all clients |
| **Market value** | `market_price × current_quantity` |
| **Unrealized P&L** | `(market_price − avg_cost) × current_quantity` |

**README assumptions to document:**
- Weighted Average Cost method used (time-box + correctness + simplicity).
- Market price proxy = latest transaction price. Deterministic, no external dependency. Clearly not a live quote.
- FIFO differs: matches each sell against oldest buy lots; realized P&L depends on purchase order; both converge on full position close but diverge mid-position.

---

## 8. Violation Rules

All in `ViolationService`. Consumes per-client transactions sorted by timestamp.

### Short Selling (`ViolationType.SHORT_SELLING`, `Severity.ERROR`)

Replay transactions in time order per `client_id + isin`, tracking running quantity. If any sell drives quantity negative, emit an error citing sell qty, held qty, and date.

Complexity: O(n log n) sort + O(n) replay.

### Concentration Risk (`ViolationType.CONCENTRATION_RISK`, `Severity.WARNING`)

From holdings, compute `holding.market_value / total_portfolio_value` per ISIN. Flag any > 0.50. Guard divide-by-zero for zero-value portfolios.

Complexity: O(h) over holdings.

### Day Trading (`ViolationType.DAY_TRADING`, `Severity.WARNING`)

**Chosen definition** (document in README): a "pair" = one buy and one matching sell of the **same ISIN** whose timestamps fall within a rolling 24-hour window. Per ISIN, sort by time; within any 24h window count `min(buy_count, sell_count)` pairs. If total pairs across all ISINs **> 3** within 24 hours, flag Day Trading.

Complexity: O(n log n) sort + O(n) window scan.

**README wording:** "The assignment's 'more than 3 Buy/Sell pairs within 24 hours' is ambiguous. We define a pair as a same-ISIN buy and sell occurring within a rolling 24-hour window, count `min(buys, sells)` per window as the number of round-trip pairs, and raise a Day Trading warning when a client exceeds 3 such pairs in any 24-hour period."

---

## 9. Health Score Formula

Located in `services/insights/scoring.py`. Pure function, no I/O. Starting score: **100**.

| Signal | Deduction |
|---|---|
| Each `SHORT_SELLING` error | −25 pts |
| Each `CONCENTRATION_RISK` warning | −15 pts |
| Each `DAY_TRADING` warning | −10 pts |
| Negative total realized P&L | −0 to −10 pts (proportional) |
| **Clamp** | `max(0, min(100, score))` |

**Examples:**
- Clean portfolio, no violations → **100**
- 1 concentration warning → **85**
- 1 short-sell error + 1 concentration warning → **60**
- 2 short-sell errors + 1 concentration warning + negative P&L → **≤ 35**

---

## 10. Implementation Roadmap

| Phase | Task | Est. |
|---|---|---|
| **0** | Repo skeleton: folders, `requirements.txt`, `.env.example`, git init, empty compose | 10 min |
| **1** | `core/config.py`, `db/base.py`, `db/session.py`, `Transaction` model, `main.py` with `create_all` + `/health` | 20 min |
| **1.5** | `enums/action.py`, `enums/violation.py` — `ActionType`, `ViolationType`, `Severity` | 10 min |
| **2** | `schemas/` all four files; `IngestionService` (parse, normalize via `ActionType`, validate, bulk insert, error report); `POST /transactions/upload` router | 30 min |
| **3** | `PortfolioService` (WAC, realized/unrealized P&L, market-price proxy); `GET /clients`, `GET /clients/{id}/portfolio` | 30 min |
| **4** | `ViolationService` (short-selling, concentration, day-trading using enums); `GET /clients/{id}/violations` | 25 min |
| **5** | `scoring.py` (deterministic health score); `InsightProvider` ABC; `OpenAIInsightProvider` (JSON mode, inject health_score, discard LLM score); `MockInsightProvider`; `factory.py`; `GET /clients/{id}/insights` | 25 min |
| **6** | 4 pytest unit tests (avg cost + qty, realized/unrealized P&L, short-sell detection, concentration detection) | 20 min |
| **7** | Vite scaffold; `types/` (4 files); `api/client.ts`, `api/hooks.ts`; `theme.ts`; all 7 components; 3 pages with MUI Tabs in `PortfolioPage`; `App.tsx`, `main.tsx` | 50 min |
| **8** | Backend `Dockerfile`, frontend `Dockerfile` (nginx), `docker-compose.yml` (volume, env passthrough), smoke test | 15 min |
| **9** | `README.md` (assumptions, stack, setup), `AGENT_USAGE.md`, seed `.db` committed | 15 min |
| **Bonus** | FIFO `PortfolioService` behind same interface; allocation pie chart | if ahead |
| **Total core** | | **~4h 10m** |

---

## Appendix — Deliberate Omissions

| Omission | Reason |
|---|---|
| Repository layer | Single-table, derive-on-read design; adds indirection with zero behavioral benefit |
| Alembic migrations | `create_all()` is sufficient for a submission; migrations add setup complexity |
| Redux / Zustand | Global client state is near zero; TanStack Query handles all server state |
| Auth / sessions | Out of scope for internal ops dashboard |
| Real-time market feeds | Out of scope; proxy is stated assumption |
| Pagination | Dataset is tiny; full-list responses are appropriate |
| CI/CD | Out of scope; Docker Compose covers the "does it run?" criterion |
