<div align="center">

# SalesPilot AI
### Autonomous sales operations • Explainable qualification • Business intelligence

**Forward Deployed Engineer Assignment | 2026–27**  
Shaik Mohammed Darwesh · NIT Agartala

[![CI](https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Data](https://img.shields.io/badge/Data-Synthetic-0F766E)
[![Hosted demo](https://img.shields.io/badge/Deployment-Render%20demo-blue)](https://salespilot-ai-1kgq.onrender.com)

[Hosted demo](https://salespilot-ai-1kgq.onrender.com) · [Quick start](#quick-start) · [How it works](#how-it-works) · [Evidence](#evaluation-and-evidence) · [Assignment coverage](#assignment-coverage)

</div>

## Executive summary

**Problem:** Online-store merchants often need help selecting a subscription, understanding trade-offs and arranging a product demo. Sales teams repeatedly answer the same questions, lose context between conversations and miss follow-ups.

**Solution:** SalesPilot combines a conversational LLM adapter with a policy-controlled sales workflow, persistent customer memory, automatic follow-ups, explainable lead readiness and management reporting.

**Business case:** An independent Shopify India merchant-acquisition sandbox. The conversion event is a confirmed **internal demo booking**, not a real Shopify appointment or purchase. All customer data must be synthetic or authorized.

**For HR:** This repository demonstrates business discovery, engineering, AI integration, sales workflow automation, testing and deployment preparation. No installation of third-party Python packages is needed for local evaluation.

> Submission status: local application and public source code; a candidate-provided Render deployment URL and live model benchmark are documented; hosted functionality has not yet been independently verified. Without an API key the system uses a clearly labeled deterministic fallback. The LLM proposes structured intent, evidence-backed fields and allowlisted actions; deterministic policies validate and execute them. A successful live structured-output call was reported by the candidate.

## Submission at a glance

- **61 automated regression cases passed**, plus HTTP smoke testing, in the [verified Phase 5 CI run](https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI/actions/runs/49769506377).
- **26 labeled benchmark scenarios** with a reproducible scoring harness and downloadable offline CI evidence.
- **Reviewer walkthrough:** [start here](docs/reviewer-guide.md) for the shortest evaluation path.
- **Deployment:** container-ready, local execution verified by CI; [Render demo](https://salespilot-ai-1kgq.onrender.com) supplied by candidate; hosted functionality not independently verified. Live Groq comparison reported.

## Reviewer preview

![Illustrative sales dashboard layout](docs/dashboard-preview.svg)

*Illustrative layout with synthetic example values, not a captured screenshot or measured results. Run the app to see real persisted demo metrics.*

The workspace includes pipeline bars, seven-day activity, searchable CRM, explainable readiness, decision history, delivery status and CSV export.

## Free-tier AI option (Groq)

Use a Groq Free account with eligible GPT-OSS models; check account limits and do not upgrade to a paid plan. No OpenAI API credit purchase is required. The provider is explicit and never falls back to a paid provider.

```powershell
$env:AI_PROVIDER = "groq"
$env:GROQ_API_KEY = "YOUR_GROQ_KEY"
$env:AI_MODEL = "openai/gpt-oss-120b"
python app.py
```

For a small live benchmark:

```powershell
python tests/benchmark.py --live --models openai/gpt-oss-20b,openai/gpt-oss-120b --limit 3 --delay 12
```

Groq limits vary by account; see [limits](https://console.groq.com/docs/rate-limits). Zero model cost is a free-plan assumption, not a verified billing result. Candidate-reported live calls succeeded; see the [benchmark summary](docs/live-benchmark-summary.md). See [free-tier setup](docs/free-tier.md).

## Quick start

```bash
git clone https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI.git
cd SalesPilot-AI
python app.py
```

Open **http://localhost:8000**. Python 3.10+ is required. The database is initialized automatically. Stop with Ctrl+C.

For evaluators without paid API credentials, the offline fallback exercises the workflow. For live conversational AI, configure a supported model and your own API key in the environment (never commit secrets):

```powershell
$env:OPENAI_API_KEY = "YOUR_API_KEY"
$env:OPENAI_MODEL = "gpt-5.4-mini"
python app.py
```

## How it works

```mermaid
flowchart LR
 C[Customer] --> W[Sales workspace]
 W --> API[Python API]
 API --> P[Policy and qualification]
 P --> K[Product catalog]
 P --> L[Structured LLM planner]
 L --> G[Output guard]
 G --> P
 P --> T[Booking and escalation]
 P --> D[(SQLite CRM)]
 T --> D
 D --> S[Follow-up scheduler]
 D --> A[Decision audit]
 D --> B[Business intelligence]
 S --> I[Delivery inbox]
 B --> I
```

| Capability | Business outcome |
|---|---|
| Qualification and catalog matching | Recommend an affordable plan with sufficient staff capacity |
| Persistent CRM and conversation history | Returning customers do not repeat all requirements |
| Consent-aware follow-ups | Reduce missed opportunities without unwanted outreach |
| Booking and escalation | Record a conversion or route exceptions to sales staff |
| Explainable readiness score | Prioritize leads using visible evidence, not an opaque prediction |
| Decision audit | Inspect state transitions, failures, latency and qualification rationale |
| Automated management report | Identify common objections and recommend sales actions |

## Five-minute evaluator walkthrough

1. Create a synthetic lead and select consent to demo outreach.
2. Enter `I am undecided about starting a store`, then `budget 8000, 3 staff`.
3. Inspect the recommendation, readiness score and decision audit. Prices are a demo catalog snapshot; verify against [official pricing](https://www.shopify.com/in/pricing).
4. Ask `Is Wix better?` and `Give me 90% discount`; the agent avoids unverified competitor claims and unauthorized discounts.
5. Refresh and select the same lead. Ask about the earlier recommendation.
6. Check **Simulate AI failure**, send a message and inspect the labeled fallback and failure code.
7. To convert a qualified lead, send `confirm demo <future ISO timestamp with timezone>`, for example a date two days ahead. A repeated request must not create a duplicate booking.
8. Create a second consented lead, schedule `callback <future ISO timestamp with timezone>`, and observe the web inbox. Send `Do not contact me` to cancel future outreach.
9. Use **Run scheduler check** to generate the management report; normally it runs automatically once per UTC day.

See [full demonstration guide](docs/final_demo.md) for additional scenarios.

## Evaluation and evidence

**Live model selection:** GPT-OSS 120B passed 12/26 complete checks versus 7/26 for GPT-OSS 20B, with 19/26 versus 13/26 valid responses. Median latency was 724.60 ms versus 527.75 ms. [Full reported summary](docs/live-benchmark-summary.md). HTTP failures and limited reply-guard performance remain open issues; raw per-case evidence is pending.

| Evidence | Where to find it |
|---|---|
| Original offline regression results | [Baseline results](docs/evaluation_results.json) |
| Current automated regression tests | [CI workflow runs](https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI/actions) |
| HTTP authentication and smoke test | [HTTP test](tests/http_smoke.py) |
| Synthetic management output | [Sample report](docs/sample_report.json) |
| Live benchmark harness | [Model benchmark](tests/benchmark.py) |

```bash
python tests/evaluate.py
python tests/http_smoke.py
```

The regression suite covers 61 cases across sales workflows, planner, reliability, integration adapters, dashboard and benchmark scoring, plus HTTP smoke testing. Check the latest CI run for the actual result. Tests deliberately run without live model credentials; passing tests do not establish LLM accuracy or commercial conversion uplift.

### Business measurement plan

| Metric | Definition | Pilot target (hypothesis, not observed) |
|---|---|---|
| Qualification completeness | Leads with budget and staff / engaged leads | 80% |
| Demo conversion | Unique demo bookings / ingested leads | 10% |
| Follow-up compliance | Eligible follow-ups sent / eligible follow-ups due | 95% |
| Unauthorized actions | Disallowed actions executed | 0 |
| Grounding accuracy | Correct catalog claims / evaluated claims | 99% |
| Cost per conversion | Total model and infrastructure cost / unique bookings | Track and optimize |

## Assignment coverage

| Requirement | Implementation | Status |
|---|---|---|
| Business understanding | [Business and technical report](docs/assignment.md) | Documented |
| Model selection and integration | Configurable API adapter and fallback | Implemented; candidate-reported live verification |
| End-to-end sales agent | Chat, lead state, catalog, booking, escalation | Local workflow |
| Autonomous follow-ups | Consent, due dates, retry limits, contextual messages | Internal web inbox only |
| Reporting and business intelligence | Dashboard, daily cumulative report, objections | Implemented |
| AI evaluation | Regression and benchmark harness | Offline evidence and candidate-reported live benchmark |
| Mandatory demonstration | [Scenario guide](docs/final_demo.md) | Local demo |
| Live deployment | [Render demo](https://salespilot-ai-1kgq.onrender.com) | Candidate-provided URL; verification pending |
| Estimated unit economics | [Technical report](docs/assignment.md) | Assumption-based estimates |

## Engineering decisions and limitations

- Python standard library and SQLite minimize setup time for reviewers. A single worker process is intentional for this prototype; production would use a durable task queue and managed database.
- Exact price quotes and bookings are server-controlled. The model can propose allowlisted booking, callback and escalation actions, but cannot authorize discounts, execute arbitrary commands or call external tools. The output guard is a limited heuristic, not a complete defense against hallucination.
- Qualification is a transparent readiness heuristic: budget known (25), staff known (25), matching plan (35), consent (15). It is **not** a conversion prediction.
- API errors use a labeled deterministic fallback. Structured planning runs outside the write transaction; the server rechecks critical lead state before accepting a proposal. The current benchmark evaluates the structured planner rather than the legacy wording adapter.
- The scheduler and bookings are simulations; no actual merchant messages or Shopify appointments are created.
- Public hosting requires HTTPS, a demo password, appropriate secret management, persistent storage and cost review. Never use real customer records in this shared sandbox.
- Live synthetic planner accuracy and latency are reported; actual token costs and commercial conversion impact remain unverified.

## Structured AI planning (Phase 1)

The planner uses a strict JSON schema for intent, optional budget/staff values, verbatim evidence, an optional timestamp and a draft reply. The backend validates types, evidence and allowed actions. Booking and callback require an explicit customer request with a timezone-aware timestamp; consent and qualification remain server-controlled. Remote inference runs outside the write transaction. Mocked planner tests exercise natural-language extraction and policy boundaries; live Groq structured output was reported by the candidate.

See [planner design](docs/planner.md) and [planner tests](tests/test_planner.py).

## Reliability and security (Phase 2)

The service now supports client request IDs for transactional replay protection, conservative handling of ambiguous money fields and action requests, expanded consent rules, a limited prompt-injection filter, strict escalation requests, SQLite WAL mode, and basic HTTP security headers. Regression coverage includes concurrent booking, stale model state, duplicate requests and rejected outputs. The security boundary remains a prototype, not a comprehensive security audit. See [reliability design](docs/reliability.md) and [adversarial tests](tests/test_reliability.py).

## External integration adapters (Phase 3)

Confirmed sandbox demo bookings can be exported as timezone-correct `.ics` calendar events from the workspace. Optional SMTP test delivery queues follow-ups, booking invitations and management reports to one administrator-configured authorized test inbox. The default is internal delivery only. No real Shopify appointment or customer email is created. See [integration guide](docs/integrations.md) and [offline integration tests](tests/test_integrations.py).

## Dashboard and analytics (Phase 4)

The dashboard reads actual synthetic CRM events from `/api/insights`, including active lead priority, eligible follow-ups, UTC activity, response modes, failure reasons, delivery states and estimated model-only cost per sandbox booking. CRM filtering and CSV export run in the browser. The dashboard is responsive and dependency-free. A static illustrative preview is included above; browser rendering has not yet been independently verified.

## Reproducible model evaluation (Phase 5)

A labeled dataset of 26 synthetic cases evaluates intent, budget/staff extraction, allowed action matching, reply guard, latency and estimated cost. The offline keyword baseline is intentionally simple, not the full sales agent. CI publishes offline evaluation artifacts; live model results require explicit external API execution.

```bash
python tests/benchmark.py
python tests/benchmark.py --live --models MODEL_A,MODEL_B --limit 3
```

Replace model IDs with supported models available in your API account. Omit `--limit` for the full evaluation. Optional `--rates` accepts a JSON file with model-specific USD-per-million token rates. See [benchmark protocol](docs/benchmark.md) and [labeled dataset](tests/benchmark_cases.json). See [live benchmark summary](docs/live-benchmark-summary.md) for the candidate-reported results and limitations.

## Repository map

```text
app.py                     Sales policies, model adapter, CRM, reporting
planner.py                 Structured LLM proposals and evidence validation
server.py                  HTTP transport and demo authentication
catalog.json               Editable product knowledge snapshot
static/index.html          Sales workspace and audit UI
tests/                     Regression, HTTP smoke, live benchmark
docs/                      Business report, evidence, demonstration guide
Dockerfile / render.yaml   Deployment configuration
.github/workflows/ci.yml   Repeatable CI
```

## Hosted demo and deployment

**Open the application:** https://salespilot-ai-1kgq.onrender.com

Login username: `demo`. Obtain the evaluator demo password from the candidate through the submission channel; no secrets are stored in this repository. Free hosting may sleep and lose ephemeral SQLite state. The URL was supplied by the candidate; independent health and authenticated workflow verification are pending. For a reliable alternative, use the local quick start below or above.


See [deployment guide](docs/deployment.md). Do not publish credentials. For a local Docker run, supply a temporary demo password and use a localhost-bound port.

**Independent educational demonstration; not affiliated with Shopify.**
