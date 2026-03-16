# Nexus: The Unified Communication Protocol (UCP)

Nexus UCP is a high-scale Message Ingestion & Orchestration Engine designed as a multi-tenant, event-driven system. It handles complex distributed state, rate-limiting, and unified message reconciliation across Discord, Slack, and WhatsApp.

## 🚀 Features

- **Unified Buffer:** Flattened ingestion API for multi-platform webhooks.
- **Worker-Queue Pattern:** Redis/Celery backed ingestion for < 200ms P95 latency.
- **AI-Native Capabilities:** 
  - Contextual RAG with `pgvector` for cross-platform querying.
  - Semantic De-duplication via LLM.
  - Smart Summary Evaluation using ROUGE metrics.
- **Production-Grade Frontend:** Next.js 14 App Router with optimistic rendering and real-time Supabase sync.
- **Resilient Infrastructure:** Backpressure control, idempotency tracking (`x-request-id`), and "Degraded" UI states.
- **CI/CD:** Automated GitHub Actions for both Frontend and Backend testing and builds.

## 🛠️ Tech Stack

- **Frontend:** Next.js 14, Tailwind CSS, Shadcn/UI
- **Backend:** FastAPI, Python, Celery, Redis
- **Database:** Supabase (PostgreSQL) + `pgvector` + Prisma
- **Auth:** NextAuth.js (Auth.js) with Refresh Token rotation
- **Observability:** Sentry + OpenTelemetry

## 📂 Project Structure

- `/frontend`: Next.js application.
- `/backend`: FastAPI service and background workers.
- `.github/workflows`: CI/CD pipelines.

## 🔧 Getting Started

### Local Setup (Backend)
1. `cd backend`
2. `python -m venv venv`
3. `source venv/bin/activate` (or `.\venv\Scripts\activate` on Windows)
4. `pip install -r requirements.txt`
5. `npx prisma generate`

### Local Setup (Frontend)
1. `cd frontend`
2. `npm install`
3. `npm run dev`

## 📊 Deployment Strategy

Designed for a **<$50/mo** footprint using serverless execution (Vercel, Fly.io) and managed DB tiers (Supabase).

---
*Built with Antigravity.*
