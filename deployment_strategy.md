# Nexus UCP Deployment Strategy & Cost Ceiling

To achieve a footprint of `<$50/mo`, the Nexus UCP architecture relies entirely on managed, pay-as-you-go serverless services, avoiding constant idle server limits.

## Infrastructure Choices

1. **Frontend (Next.js 14)**:
   - **Provider**: Vercel (Hobby / Pro tier)
   - **Cost**: $0 - $20/mo
   - **Notes**: Offloads static assets effectively, only paying for serverless edge queries to Supabase.

2. **Ingestion Layer (FastAPI & Celery)**:
   - **Provider**: Fly.io / Render (Micro VMs)
   - **Cost**: ~$5 - $10/mo
   - **Notes**: FastAPI auto-scales its footprint. Celery worker queue is kept small (1-2 lightweight VMs) since latency is bound by Supabase and OpenAI, not CPU.

3. **Database (Supabase PostgreSQL + pgvector)**:
   - **Provider**: Supabase
   - **Cost**: $25/mo (Pro tier for production vector and realtime capacities)
   - **Notes**: Avoids managing a custom PostgreSQL instance with pgvector. Includes Redis (via Auth rate limits or separate Upstash Redis for BullMQ/Celery).

4. **Queueing Cache (Redis + BullMQ/Celery broker)**:
   - **Provider**: Upstash Serverless Redis
   - **Cost**: Pay-per-request (often free-tier or <$2/mo for small webhook volumes)

5. **AI Services**:
   - **Provider**: OpenAI (GPT-4o mini, text-embedding-3-small)
   - **Cost**: <$3/mo (Tokens are extremely cheap for small context deduplications and vectors)

## Total Estimated Maximum: ~$45 - $50/month
