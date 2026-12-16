# Deployment and reviewer runbook

Local run: Python 3.10+, `python app.py`, visit http://localhost:8000. No API key required for fallback mode.

Docker:
```bash
docker build -t salespilot .
docker run --rm -p 127.0.0.1:8000:8000 -v salespilot-data:/data -e DEMO_PASSWORD=local-review-only salespilot
```
Login user demo, password local-review-only. For hosted environments use a generated password, HTTPS, and the host's secret manager.

Render Blueprint: import render.yaml, confirm plan and disk charges, configure OPENAI_API_KEY and an available OPENAI_MODEL; preserve DB_PATH=/data/sales.db on persistent disk. Free ephemeral hosts may use /tmp/sales.db but may lose records and interrupt scheduled tasks. Verify /health, unauthorized API rejection, and an actual successful LLM turn. Do not mark live deployment or model benchmark complete without evidence.

The application is intentionally single-instance. Do not use real merchant data. This is not an official Shopify integration.

Current submission: local demo, deployment files provided, no hosted URL.

For Groq Free, set AI_PROVIDER=groq, GROQ_API_KEY in the hosting secret manager, AI_MODEL=openai/gpt-oss-20b. Set DB_PATH=/tmp/sales.db only for ephemeral free hosting. Do not use the paid starter Blueprint if you want no hosting charges.
