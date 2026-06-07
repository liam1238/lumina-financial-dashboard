# AI-Assisted Financial Operations Dashboard

An internal financial operations dashboard for Lumina Capital. The application ingests client transaction data from Excel spreadsheets, persists validated rows to SQLite, computes portfolio holdings and P&L using weighted-average-cost accounting, detects compliance rule violations, and surfaces AI-assisted portfolio health insights through a React dashboard. The full stack runs locally or via Docker Compose with a single command.

For implementation transparency, see [AGENT_USAGE.md](AGENT_USAGE.md). For the full technical blueprint, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Features

- **Excel transaction upload** — Accept `.xlsx` files via multipart upload with per-row validation and error reporting
- **Validation** — Quantity/price checks, action normalization (`buy`/`sell`), duplicate detection, required-field validation
- **SQLite persistence** — Transactions stored in SQLite (local file or Docker named volume)
- **Portfolio calculation** — Weighted Average Cost (WAC) replay per client and ISIN
- **Realized / Unrealized P&L** — Realized on sells; unrealized using a deterministic market-price proxy
- **Rule violations** — Short selling, concentration risk (>50%), and day trading detection
- **AI insights** — Portfolio summary, risk observations, and suggested actions via OpenAI
- **Mock fallback** — Deterministic insight provider when `OPENAI_API_KEY` is missing or OpenAI fails
- **React dashboard** — Upload, clients list, and portfolio detail with holdings and Action Center tabs
- **Docker deployment** — One-command startup with nginx `/api` reverse proxy and persistent SQLite volume

---

## Tech Stack

### Backend

- FastAPI
- SQLAlchemy 2.0
- SQLite
- Pydantic v2
- pandas / openpyxl

### Frontend

- React
- TypeScript
- Vite
- Material UI (MUI)
- TanStack Query
- Axios

### Infrastructure

- Docker
- Docker Compose
- nginx (production frontend proxy)

### AI

- OpenAI API (`gpt-4o-mini`)
- Mock provider fallback

### Testing

- pytest (7 service-level unit tests)

---

## Architecture

The backend follows a **Router → Service → Models** pattern with Pydantic schemas at the HTTP boundary only.

- **Routers** handle HTTP — no SQL, no business math
- **Services** own all business logic and database queries
- **Models** persist the single `transactions` table

There is **no Repository layer**. With one table and a derive-on-read design, a repository would add indirection without benefit.

**Persisted:** raw `Transaction` rows only.

**Derived on read:** portfolio holdings, client summaries, violation lists, health scores, and AI insight context.

```
Router  →  Service  →  Models
Schema validates/serializes at the router boundary
```

Full contracts, formulas, and violation rules: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

---

## Project Structure

```
IBI task/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/           # Settings (DATABASE_URL, OPENAI_*)
│   │   ├── db/             # SQLAlchemy engine and session
│   │   ├── enums/          # ActionType, ViolationType, Severity
│   │   ├── models/         # Transaction ORM model
│   │   ├── schemas/        # Pydantic request/response DTOs
│   │   ├── services/       # Ingestion, portfolio, violations, insights
│   │   └── routers/        # health, transactions, clients
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/            # Axios client and TanStack Query hooks
│   │   ├── components/
│   │   ├── pages/
│   │   └── types/
│   ├── nginx.conf          # Docker: /api proxy + SPA fallback
│   ├── vite.config.ts      # Dev: /api proxy to localhost:8000
│   └── Dockerfile
├── docs/
│   ├── ARCHITECTURE.md
│   └── PROJECT_STATUS.md
├── docker-compose.yml
├── transactions_sample.xlsx
├── README.md
└── AGENT_USAGE.md
```

---

## API Endpoints

| Method | Endpoint                          | Description                                                                                        |
| ------ | --------------------------------- | -------------------------------------------------------------------------------------------------- |
| `POST` | `/transactions/upload`            | Upload `.xlsx` file (field: `file`). Returns processed/inserted/skipped counts and per-row errors. |
| `GET`  | `/clients`                        | List all clients with portfolio value, holdings count, and violation counts.                       |
| `GET`  | `/clients/{client_id}/portfolio`  | Holdings, totals, realized/unrealized P&L for a client.                                            |
| `GET`  | `/clients/{client_id}/violations` | Compliance violations (short selling, concentration, day trading).                                 |
| `GET`  | `/clients/{client_id}/insights`   | AI-generated insight with server-computed health score.                                            |
| `GET`  | `/health`                         | Health check (`status`, `db` connection).                                                          |

Interactive API docs: **http://localhost:8000/docs**

---

## Running Locally

### Prerequisites

- Python 3.12+
- Node.js 20+
- (Optional) Docker and Docker Compose

Copy environment template and set your OpenAI key if desired:

```bash
cp .env.example .env
# Edit .env — OPENAI_API_KEY is optional (mock provider used when unset)
```

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API: http://localhost:8000  
Swagger: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard: http://localhost:5173

The Vite dev server proxies `/api` → `http://localhost:8000` (same path rewrite as Docker nginx).

### Docker

From the project root:

```bash
docker compose up --build
```

| Service         | URL                        |
| --------------- | -------------------------- |
| **Frontend**    | http://localhost:8080      |
| **Backend API** | http://localhost:8000      |
| **Swagger**     | http://localhost:8000/docs |

The browser calls same-origin `/api/*`; nginx in the frontend container proxies to the backend service. SQLite persists in the `lumina_data` Docker volume at `/data/lumina.db`.

Optional: set OPENAI_API_KEY and OPENAI_MODEL in a root .env file before starting Compose. If no API key is provided, the application automatically falls back to the built-in MockInsightProvider without requiring any code changes.

---

## OpenAI Configuration

The application supports **two AI execution modes** and automatically switches between them without requiring any code changes.

### OpenAI mode

If an `OPENAI_API_KEY` is provided, the backend uses the OpenAI API to generate portfolio summaries, risk observations, and suggested actions.

Example:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o-mini
```

The AI model receives only **precomputed portfolio data**, including:

- Portfolio value
- Holdings
- Violations
- Health score

It is responsible for generating **natural-language insights only**.

Financial calculations such as portfolio value, P&L, violation detection, and health score remain fully deterministic and are computed by the backend.

### Mock mode

If `OPENAI_API_KEY` is not configured, or if the OpenAI API request fails for any reason (timeout, quota, network error, etc.), the application automatically falls back to the built-in `MockInsightProvider`.

The mock provider produces deterministic portfolio summaries using the same backend-computed inputs, allowing the application to remain fully functional without external AI services.

No code changes are required to switch between providers.

Simply:

- add `OPENAI_API_KEY` → OpenAI provider is used
- remove `OPENAI_API_KEY` → Mock provider is used

The frontend behaves identically in both modes. The only visible difference is the provider label (`openai` or `mock`) displayed in the Portfolio Insights panel.

---

### Sample data

Upload `transactions_sample.xlsx` from the project root via the dashboard Upload page or:

```bash
curl -X POST -F "file=@transactions_sample.xlsx" http://localhost:8000/transactions/upload
```

---

## AI Design

The insights endpoint uses a deliberate separation between deterministic computation and LLM narration:

- **OpenAI is narrative only** — The model receives pre-computed holdings, violations, and health score. It returns `summary`, `risk_observations`, and `suggested_actions` in JSON mode. It never computes portfolio values, P&L, or violation counts.
- **Health score computed server-side** — `scoring.py` derives a 0–100 integer from violation types and P&L signals. Any `health_score` in model output is discarded and replaced with the server value.
- **Mock fallback** — If `OPENAI_API_KEY` is unset or OpenAI returns an error, `MockInsightProvider` generates deterministic insights from the same inputs so the dashboard remains fully functional.

---

## Testing

From the `backend/` directory:

```bash
pytest
```

**7 passing tests** cover service-level business logic:

| Test area             | What is verified                                                           |
| --------------------- | -------------------------------------------------------------------------- |
| Weighted Average Cost | Multi-price buys update average cost; partial sell leaves correct quantity |
| Realized P&L          | `(sell_price − avg_cost) × sell_qty` accumulation                          |
| Unrealized P&L        | Latest transaction price used as market-price proxy                        |
| Short selling         | Sell exceeding held quantity emits `SHORT_SELLING` error                   |
| Valid sequence        | Clean buy/sell sequence produces no short-selling violation                |
| Concentration risk    | Single-ISIN portfolio above 50% triggers warning                           |
| Day trading           | More than 3 same-ISIN buy/sell pairs in a 24h window triggers warning      |

Tests use in-memory SQLite — no external services required.

---

## Assumptions

### Cost basis

**Weighted Average Cost (WAC)** is the primary cost-basis method. Average cost updates on buys and remains unchanged on sells. Realized P&L on a sell is `(sell_price − avg_cost) × sell_qty`.

**FIFO is intentionally omitted** — documented as an optional assignment bonus only. FIFO would match sells against oldest buy lots and can diverge from WAC mid-position.

### Market price

**Latest transaction price** per ISIN (across all clients, by max timestamp) is used as the market-price proxy for market value and unrealized P&L. This is deterministic and does not call external market data feeds.

### Day trading rule

The assignment's "more than 3 Buy/Sell pairs within 24 hours" is ambiguous. This implementation defines a **pair** as a same-ISIN buy and sell within a rolling 24-hour window, counts `min(buys, sells)` per window as round-trip pairs, and raises a `DAY_TRADING` warning when a client exceeds 3 such pairs in any 24-hour period.

### Health score

Starting score: 100. Deductions: −25 per short-selling error, −15 per concentration warning, −10 per day-trading warning, up to −10 for negative realized P&L (proportional). Clamped to [0, 100].

### Ingestion

The sample spreadsheet uses `ClientId` / `TransactionId` column names; the ingestion service maps these to `client_id` / `transaction_id`. Duplicate `transaction_id` values (in-file or in DB) are reported per row but do not block valid rows from inserting.

---

## Future Improvements

- **FIFO accounting** — Alternative cost-basis method behind the same portfolio interface
- **PostgreSQL** — Replace SQLite for multi-user production deployment
- **Authentication** — Role-based access for internal ops users
- **Historical market prices** — External price feed instead of latest-transaction proxy
- **Better AI recommendations** — Richer prompts, structured risk scoring, or tool-augmented retrieval over policy documents

---

## Documentation

| Document                                         | Purpose                                                                |
| ------------------------------------------------ | ---------------------------------------------------------------------- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)     | Full architecture reference — API contracts, formulas, violation rules |
| [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) | Implementation status and phase handover                               |
| [AGENT_USAGE.md](AGENT_USAGE.md)                 | AI-assisted development transparency report                            |

---

## Screenshots

### Upload Dashboard

![Upload Dashboard](docs/screenshots/upload.png)

### Clients List

![Clients](docs/screenshots/clients.png)

### Portfolio View

![Portfolio](docs/screenshots/portfolio.png)

### Action Center

![Action Center](docs/screenshots/action-center.png)
