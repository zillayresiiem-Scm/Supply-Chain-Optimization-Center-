# Supply Chain Optimization Center

A full-stack supply chain management platform with AI-powered demand forecasting and replenishment optimization.

## Stack

| Layer | Technology |
|-------|-----------|
| Backend API | FastAPI (Python 3.11) |
| Frontend | Next.js 14 + TypeScript + Tailwind CSS |
| Workers | Celery + Redis |
| Database | PostgreSQL 15 + SQLAlchemy + Alembic |
| ML Package | Pure-Python forecasting & optimization |
| Auth | JWT + RBAC (viewer / planner / admin) |

## Quick Start (Docker)

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start all services (API, Web, DB, Redis, Worker)
docker-compose up --build

# 3. Open the app
open http://localhost:3000
```

### Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@scoc.dev | admin123 |
| Planner | planner@scoc.dev | planner123 |
| Viewer | viewer@scoc.dev | viewer123 |

## Local Development

### API (FastAPI)

```bash
cd apps/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export DATABASE_URL=postgresql://scoc:scoc_secret@localhost:5432/scoc_db
export SECRET_KEY=local-dev-secret
export CELERY_BROKER_URL=redis://localhost:6379/0
export CELERY_RESULT_BACKEND=redis://localhost:6379/0

alembic upgrade head
python -m app.seed          # Load demo data
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend (Next.js)

```bash
cd apps/web
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Frontend: http://localhost:3000

### Celery Worker

```bash
cd apps/api
celery -A app.worker.celery_app worker --loglevel=info --beat
```

## Features

- **Dashboard** — 12 KPIs: inventory value, OTIF, stockout risk, order fill rate, cash cycle
- **Inventory** — Items, stock on hand by warehouse, inbound/outbound transactions
- **Procurement** — Purchase orders lifecycle, vendor scorecards, receipt tracking
- **Sales** — Customer orders, fulfillment status, order lines
- **Logistics** — Shipment tracking, carrier OTIF %, exception alerts
- **Production** — Work orders with progress bars, Bills of Material
- **Planning** — AI demand forecasting (Holt/EMA/SMA), replenishment recommendations (accept/dismiss)
- **Finance** — AP/AR invoices, landed cost breakdown (freight + duties + insurance)

## Project Structure

```
.
├── apps/
│   ├── api/            # FastAPI application
│   │   ├── app/
│   │   │   ├── models/     # SQLAlchemy models (8 modules)
│   │   │   ├── routers/    # API endpoints (8 routers)
│   │   │   └── worker/     # Celery tasks + beat schedule
│   │   └── alembic/    # DB migrations
│   └── web/            # Next.js frontend
│       └── src/
│           ├── app/        # App Router pages
│           ├── components/ # Shared components
│           └── lib/        # API client + auth context
├── packages/
│   └── ml/             # Forecasting & optimization algorithms
├── docker-compose.yml
└── .env.example
```

## CI/CD

GitHub Actions runs on push/PR to `main` and `develop`:
- **ML tests** — pytest for optimization & forecasting modules
- **API tests** — pytest with live PostgreSQL + Redis
- **Web build** — TypeScript check + Next.js production build
