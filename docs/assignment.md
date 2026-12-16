# SalesPilot AI
## Forward Deployed Engineer Assignment | 2026-27

### Executive summary
Shopify India is a commerce platform supporting online and in-person selling. Prospective merchants may struggle to choose among plans, assess total cost, or determine which capabilities suit their team. SalesPilot is an independent sales workflow sandbox that captures a lead, qualifies needs, grounds recommendations in a maintained catalog, records an explicit demo booking, and turns conversations into CRM data and a management inbox report. It does not act on behalf of Shopify or create real subscriptions. This project demonstrates a working local vertical slice, not a production deployment.

### A. Business understanding
Target segments: solo entrepreneurs (Basic), small teams (Grow), regional/international merchants requiring advanced staff and shipping capabilities (Advanced), and complex enterprises requiring human review (Plus). Published plan information was retrieved on 16 December 2026 from https://www.shopify.com/in/pricing and https://www.shopify.com/in/about. The proposed acquisition funnel is an illustrative design, not a claim about Shopify's internal sales process.

Journey: visitor discovers product -> inquiry -> needs discovery -> qualification -> plan recommendation -> objections -> explicit demo consent -> sandbox booking -> human handover where appropriate. A merchant may return or opt out at any stage. In this prototype a lead is qualified if its declared monthly budget and additional staff count match a non-enterprise plan; an enterprise prospect should be escalated. The demo conversion requires a matching plan plus a future timezone-aware timestamp and explicit confirmation. Count unique booked leads, not repeated messages. No revenue is recognized.

Pain points and treatments:
- Plan complexity: ask for budget and staff, choose the lowest monthly plan that satisfies both.
- Cost sensitivity: distinguish monthly billing from annual-equivalent rates; do not fabricate promotions or taxes.
- Competitor comparison: identify comparison dimensions such as hosting, staff, payment costs and maintenance; defer unverified specifics.
- Unauthorized discount: reject and offer review, never modify catalog price.
- Indecision: leave a consented follow-up pending, with transparent opt-out.
- Complex integration or enterprise quote: create a human-review outbox record.

Catalog snapshot (INR, monthly billing / annual monthly equivalent): Basic 1,994 / 1,499 (zero additional staff); Grow 7,447 / 5,599 (up to five staff); Advanced 30,164 / 22,680 (up to fifteen staff); Plus starts at 175,000, with contract terms requiring verification. The Plus numeric staff placeholder in the catalog is not used for automatic matching. Prices are maintained separately and official current terms must be rechecked before the live demo.

Business value hypotheses: reduce manual qualification minutes per inquiry, reduce unanswered leads, shorten response time, capture structured objections, and improve qualified-demo booking rate. Validate with a randomized pilot against manual triage; do not infer causal improvement from synthetic tests. Primary outcome is booked demos / unique ingested leads, supplemented by qualified-booking rate, lead handling time, opt-out rate, and cost per booked demo.

### B. Model selection and integration
Default candidate GPT-5.4-mini through the OpenAI chat-completions API; configurable model identifier and token rates. Selected as a smaller conversational model candidate to balance cost and capability. A larger GPT-5.2 candidate is included in the optional benchmark; the expected trade-off is higher token expense and potentially different response quality and latency, not an observed result. Provider pricing reference: https://developers.openai.com/api/docs/pricing (retrieved 16 December 2026). Configured illustrative rates: USD 1.50 per million input tokens and USD 9.00 per million output tokens for the default candidate; verify actual applicable account and processing tier before use. Alternatives: local open-weight model (privacy and predictable hosting, but requires memory/compute and evaluation), larger model (potentially improved reasoning, higher cost), pure rules (reliable for narrow actions, insufficient natural-language breadth). No model has been benchmarked live in this environment.

The LLM receives a system policy, catalog JSON, lead state, recommendation and last ten messages. The agent uses the model for free-form wording, contextual responses, and objections, with bounded context and a 20-second request timeout. Pricing and action execution are deterministic server-side. A simple output guard rejects digit-containing text and selected unauthorized-action phrases; the server appends catalog prices. This is deliberately conservative and may reject legitimate numerical descriptions; it is not a complete hallucination defense. A labeled rules fallback remains available if the key is missing, the provider fails or the guard rejects the response. The live model does not extract arbitrary budget/staff language into structured fields; current extraction uses explicit patterns, which is an important limitation.

No vector database or embedding model is necessary for four products; whole-catalog retrieval keeps the proof of concept simple and auditable. For larger catalogs, evaluate hybrid lexical/vector retrieval and source versioning. Speech models are excluded because the chosen channel is text web chat. Lead qualification is deterministic because no authorized labeled conversion dataset exists. Sentiment/predictive scoring is a future experiment, not an implemented feature.

### C. Architecture and workflow

```mermaid
flowchart TD
    U[Customer / operator browser] --> H[HTTP JSON API]
    H --> P[Policy and lead qualification]
    P --> C[Versioned local product catalog]
    P --> M[Optional conversational LLM]
    M --> G[Output guard]
    G --> P
    P --> D[(SQLite CRM and message log)]
    P --> B[Demo booking / escalation tools]
    B --> D
    W[30-second scheduler] --> D
    W --> O[Follow-up and management outbox]
    O --> D
    D --> R[Dashboard and reports]
    R --> U
```

Use Python 3.10+ standard library to reduce installation failures and enable reproducible execution on a basic laptop. SQLite provides transactions and durable data for one small instance; a managed PostgreSQL database and worker queue would be appropriate for multi-instance deployment. Vanilla JavaScript and CSS make the dashboard independent of a build tool. The original Flask approach was replaced because dependency downloads were unavailable in the build environment. Docker configuration packages the single-process service for a private demonstration.

Entities: leads (ID, synthetic name, consent, lifecycle, budget, additional staff, plan, latest objection, attempt count, due date and structured summary); messages (lead, role, timestamp, mode, latency, token count, estimated cost); bookings (unique lead, timestamp); outbox (lead, event type, message, timestamp); reports (one per UTC date). IDs are generated server-side. SQL parameters are bound; the browser displays user content as text rather than injected HTML. The application is not authenticated: local or private access only.

API contract: POST /api/leads {name,consent}; POST /api/chat {lead,text,simulate_failure}; GET /api/leads; GET /api/leads/{id}/messages; GET /api/catalog; GET /api/dashboard; GET /api/outbox; POST /api/demo/tick. A model has no direct database privileges. The policy executes only internal actions and no external customer messaging, payments or actual calendar operations. Demo booking uses `confirm demo <future ISO timestamp>` and callbacks use `callback <future ISO timestamp>`. Explicit phrases are required for reliable action authorization.

### D. Follow-up autonomy and consent
The worker polls every 30 seconds while the app runs. An engaged or qualified consented lead is automatically scheduled after 24 hours of inactivity. When due, it writes a contextual follow-up into the web inbox and persists the attempt count. Backoff intervals are two and four days after the first and second attempts; stop after three. Explicit callback timestamps override the default due date, subject to consent and lifecycle checks. Conversion, opt-out, lost status and escalation clear future outreach. Consent defaults to false. The web inbox is the only channel; multichannel selection and external email/WhatsApp delivery are deliberately excluded. Opt-out expressions are pattern matched; robust natural-language consent handling and identity verification remain future work. The scheduler uses a write transaction to prevent concurrent worker ticks from duplicating a due event in this single database. A report is emitted after 18:00 UTC once per date, or via a demo trigger. Downtime can delay or miss a report; production scheduling needs catch-up and delivery retry semantics.

### E. Reporting and management intelligence
The dashboard reads the CRM dynamically: status counts, lead volume, conversion percentage, latest product recommendation demand, latest objection distribution, lead summaries, average latency, token/cost totals and fallback count. Funnel stages are current-state counts rather than a historical transition funnel. The daily report is a cumulative snapshot sent to the in-app management outbox; it identifies the top recorded objection, recommends a response, and reports the pending follow-up queue. The report does not represent real sales or email delivery. The sample is generated by the synthetic regression suite and stored in sample_report.json. Lost reasons are limited to explicitly captured objections and not-interested disposition. Historical event analytics, richer intent summaries and reporting-period cohorts are improvements.

Sample management interpretation from the regression cohort: 11 synthetic leads, one booked demo (9.09%), five currently qualified, one engaged, two new, one escalated and one opted out. Grow is recommended to seven leads (including leads no longer qualified); discount and competitor objections occur once each. These are controlled test fixtures, not measured market demand. Investigate the qualified queue, prepare verified competitor materials and route discount requests to authorized humans. The report includes a machine-generated recommendation based on the top recorded objection.

### F. Evaluation, reliability and improvement
Observed offline regression: 11/11 assertions passed across undecided, competitor, discount, returning, contradictory, simulated AI failure, opt-out, duplicate-safe conversion, consented follow-up, escalation and report generation. An independent HTTP smoke test verified homepage, ingestion, chat and dashboard over a local HTTP connection. No browser visual test, Docker build, live provider call or production load test was performed. The fallback latency in evaluation_results.json measures local execution only and the zero model cost reflects no paid calls. It must not be used as a production AI performance estimate.

Proposed release gates (targets, not achieved outcomes):
- Product accuracy >= 98% of verifiable claims on a labeled set of at least 100 diverse messages; compare prices and features to catalog version.
- Hallucination rate <= 2% (unsupported claims / reviewed factual claims), zero invented discounts or actions.
- Qualification accuracy >= 95% against independently labeled cases; include incomplete/ambiguous and adversarial data.
- Task completion >= 95% on a suite covering booking, callback, memory, escalation and consent; 100% on explicit opt-out and idempotent booking tests.
- Conversation quality and objection effectiveness: two reviewers grade factuality, relevance, empathy and next-step usefulness 1-5; target mean >= 4. Report agreement and disagreements.
- Conversion: unique bookings / ingested leads, compare with baseline pilot. Customer experience: optional consented post-chat satisfaction survey, response rate and complaint rate.
- Reliability: simulate network timeout, malformed output, unavailable model and database failures; monitor recovery and duplicate rate. Current test simulates a model failure before the request and does not exercise actual HTTP timeouts.
- Latency: measure end-to-end p50/p95 by mode; proposed p95 < 5 seconds for live AI, < 500 ms fallback under a defined test load. Measure cost per interaction and conversion from actual provider usage.

Use the optional benchmark script with real credentials to compare candidates on identical prompts. It records elapsed time, output and a narrow guard pass flag; manual semantic review remains required. A five-case benchmark is a smoke test, not statistically meaningful. Expand to labeled holdout cases, grade responses blind to model, report confidence intervals, and select the cheapest candidate meeting quality gates. Current benchmark results are unavailable, not fabricated.

Improvement loop: review fallback counts and failed cases daily, label unsupported claims and missing intents, add regression examples, modify prompts/catalog/policies under version control, rerun evaluation on a frozen holdout, and release only when critical safety checks pass. This is a documented human-in-the-loop process, not automatic retraining. The current system detects some incorrect behavior via guard rejection and explicit conflict detection; it does not automatically learn from chats.

### G. Estimated unit economics
Illustrative assumptions per lead: 6 model turns, 1,000 input tokens and 200 output tokens per turn; USD 1.50/1M input and USD 9/1M output. Per model turn = (1000*1.50 + 200*9)/1,000,000 = USD 0.00330. Per lead = USD 0.01980. At 1,000 leads/month, model cost USD 19.80. Assume USD 15/month private hosting and USD 10/month storage/monitoring: total USD 44.80, excluding taxes, human review and external channel charges. At an assumed 10% booking rate, USD 0.448 per booked demo; at 5%, USD 0.896; at 20%, USD 0.224. These are scenario estimates rather than observed costs, and actual context length, retries, provider prices and conversion rates vary. Compare against manual qualification costs only after collecting a baseline. The model adapter records successful accepted usage; rejected or failed calls may incur unrecorded charges, so reconcile with provider invoices.

### H. Deployment and five-day plan
Day 1: verify catalog and funnel, define conversion and policy. Day 2: connect live model, evaluate candidate models, fix prompt and extraction gaps. Day 3: validate workflows, scheduler and dashboard. Day 4: deploy behind private authentication with persistent storage, perform real-provider failure and browser tests. Day 5: rehearse live changes, record observed evidence, submit repo and private URL. The provided prototype covers much of days 1-3 offline; hosting, credentials and live model evaluation remain outstanding. Use README instructions for deployment. No claim of a publicly deployed application is made.

### I. Known limitations and next steps
Authentication, authorization and tenancy are absent; do not expose publicly. Model integration is written but unverified without API access. Natural-language field extraction, broad opt-out recognition, enterprise quoting and objection histories are limited. Single-process database writes may block under model calls; separate inference from write transactions and use optimistic version checks. Implement robust JSON schema validation and source-attributed structured model outputs. Add true CRM/calendar/email integrations only with authorization; implement opt-in preferences and delivery retries. Add historical stage events, daily cohort metrics, source provenance and stale-catalog alerts. Introduce encrypted storage, retention policies, RBAC, audit logs, load tests and monitoring before production. Build richer semantic evals and a consented pilot to estimate business value. The demo uses an internal booking rather than a real subscription conversion. External reports and multichannel outreach are not implemented. These limitations matter for full assignment acceptance.

### J. Deliverable mapping
Source code and Git commits: included locally. Business problem, architecture, model selection, evaluation plan, economics and limitations: this report. Dashboard: browser UI. Sample automated management report: sample_report.json. Observed offline results: evaluation_results.json. Live deployed URL and real-model benchmarking: pending user credentials and hosting. No real customer communications were initiated.
