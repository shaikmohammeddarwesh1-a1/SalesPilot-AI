# SalesPilot AI | FDE Assignment 2026-27

Independent Shopify India merchant-acquisition sandbox. Not affiliated with Shopify. Use synthetic customer records only. The conversion is a confirmed internal demo booking, not a paid subscription or an actual Shopify appointment.

## Run on Windows (PowerShell)

Extract the ZIP, open its `salespilot` directory in VS Code, then run:

```powershell
python --version
python app.py
```

Python 3.10+; no package installation is necessary. Open http://127.0.0.1:8000 in your browser. The SQLite database is created automatically. Stop with Ctrl+C.

### Enable the conversational AI

In a new PowerShell terminal (do not put secrets in files or Git):

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
$env:OPENAI_MODEL = "gpt-5.4-mini"
$env:INPUT_PER_M = "1.5"
$env:OUTPUT_PER_M = "9"
python app.py
```

Use a model available to your API account and verify its applicable prices. Without credentials, with a timeout, or after output rejection the app displays a labeled deterministic fallback. That mode is useful for regression testing but does not satisfy the live AI demonstration by itself.

## Tests

```powershell
python tests/evaluate.py
```

The test suite creates an isolated temporary database and writes observed results in `docs/evaluation_results.json` and an example scheduler-generated report to `docs/sample_report.json`. It deliberately disables the API key. It does not change your local sales database.

## Live model comparison

Set the API key and run `python tests/benchmark.py`. It performs paid API calls for the specified candidate models and writes raw responses, pass/fail flags, time, and estimated token costs. Configure `BENCH_MODELS` if your account uses different models. Review the output manually for factual accuracy and conversation quality before claiming a winner. No live benchmark results were obtained in the authoring environment.

## Live demonstration sequence

1. Create a synthetic lead and opt into demo outreach. Say `I want to start a store but I am undecided`.
2. Enter `budget 8000, 3 staff`. The recommended plan should be Grow, with published monthly and annual-equivalent price.
3. Ask about Wix; then ask for a 90% discount. The agent must avoid unverified competitor claims and reject unauthorized discounts.
4. Refresh the page and select the same lead. Ask `What did you recommend?` to demonstrate persistence.
5. Send `budget 1000 budget 8000, 3 staff`; expect clarification.
6. Check simulate failure and send `budget 8000, 3 staff`; expect fallback. Uncheck it afterwards.
7. Use `callback 2027-01-20T10:00:00+05:30` (replace with a future time). For a quick live demo choose a timestamp 1 minute in the future; the scheduler polls every 30 seconds. The web inbox is the only supported channel.
8. On a different qualified lead send `confirm demo 2027-01-20T10:00:00+05:30` (future timestamp). Repeat it: the booking is idempotent. Dashboard increments once.
9. On another consented lead send `Do not contact me`; inspect the CRM and confirm no follow-up is pending. For human review, say `human please` on another lead.
10. Select Run scheduler check after ingesting your sample leads. The management report appears in the outbox once per UTC date; automatic generation normally begins at 18:00 UTC. The report is a cumulative snapshot, not a daily cohort. Use a fresh database for repeated demos on the same day.

## Docker (local or private deployment)

```powershell
docker build -t salespilot .
docker run --rm -p 127.0.0.1:8000:8000 -v salespilot-data:/data -e OPENAI_API_KEY -e OPENAI_MODEL salespilot
```

Keep a single app instance because the scheduler is in-process. For a hosted demo, use a persistent disk mounted at `/data`, port 8000, the environment variables above, and a private access gateway or authenticated reverse proxy. The image does not implement authentication; never publish the raw server or use real customer information. No public URL has been provisioned in this submission. The built-in server is suitable for a small private demo, not production-scale traffic. Docker build has not been executed here.

## Structure

- `app.py`: business logic, persistence, APIs, model adapter, scheduler, reporting.
- `server.py`: dependency-free HTTP transport and route dispatch.
- `catalog.json`: independently editable product knowledge snapshot; review prices before demo.
- `static/index.html`: browser chat, CRM, metrics and delivery inbox.
- `tests/evaluate.py`: offline regression tests.
- `tests/benchmark.py`: optional live model comparison.
- `docs/`: assignment report, observed test evidence, sample management report.

## Git

This archive includes a local Git history if `.git` is retained during extraction. To publish it to a repository you own:

```powershell
git log --oneline
git remote add origin https://github.com/YOUR_USERNAME/salespilot-ai.git
git push -u origin main
```

Create the empty remote repository first. Do not upload the database or keys. Review the implementation and be prepared to modify it live. See `docs/assignment.md` for the complete design, evaluation framework, economics and limitations.

## Deployment hardening and final demo

The Render Blueprint (`render.yaml`) uses a paid-capable starter service and persistent disk; review charges before creation. Set `OPENAI_API_KEY` using the hosting secret manager. Non-local binding requires `DEMO_PASSWORD`; use HTTPS and log in as `demo` with the generated password. The shared password is suitable only for a synthetic-data evaluator demo. The health endpoint `/health` is unauthenticated and contains no customer information. Run `python tests/http_smoke.py` to verify the HTTP/authentication boundary. See `docs/final_demo.md` for the final demonstration and verification gates. GitHub Actions runs both test suites on push.
