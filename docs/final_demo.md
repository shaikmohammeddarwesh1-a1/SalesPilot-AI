# Final demonstration and handover

## Deployment gate
Create an empty GitHub repository SalesPilot-AI, then run the commands in README. Import the repository as a Render Blueprint using render.yaml. The starter service and persistent disk may incur charges; review pricing before provisioning. Set OPENAI_API_KEY in the service environment (never commit it). Use the generated DEMO_PASSWORD with username demo via HTTPS. This is shared demo authentication, not production multi-tenant isolation. Use synthetic data only. Health endpoint is public and returns only ok. Keep one instance because SQLite and the scheduler are single-process designs.

## Live demonstration (10 minutes)
1. Open the application, authenticate, and create a synthetic merchant with follow-up consent. Ask: I am interested but undecided. Explain missing qualification fields.
2. Send budget 8000, 3 staff. Explain deterministic catalog selection, then ask about Wix. Demonstrate grounding and no unverified competitor pricing.
3. Ask for a 90% discount. Explain why the model cannot authorize discounts.
4. Reload and select the same lead. Ask what plan was recommended. Show persisted messages.
5. Create a different lead and send budget 1000 budget 8000, 3 staff. Show clarification rather than overwriting contradictory data.
6. Simulate a failure using the UI failure option. Show fallback mode and successful response.
7. On a qualified lead send confirm demo followed by a future ISO timestamp including timezone (for example 2027-01-01T10:00:00+05:30, only if still future). Repeat the same confirmation; demonstrate idempotency and dashboard count. This creates a local booking, not an actual Shopify appointment.
8. On a separate lead send callback with a near-future ISO timestamp including timezone. After it becomes due, use the scheduler tick control or allow the running scheduler to process it. Show the outbox. Then opt out with Do not contact me and show consent revoked and due cleared.
9. Use another lead to request human review. Show the escalation in the outbox.
10. Generate the management report using the tick control; the scheduler also runs automatically and creates one report per UTC day after 18:00. Show report recommendations, funnel and latency. A generated report is a cumulative snapshot, not a daily cohort.

## Evaluator change requests
- Update plan price: edit catalog.json; recommendations read the current file. Run regression tests, adjusting hardcoded expected values only when the source change is legitimate.
- Change follow-up policy: inspect worker_tick and due/attempts checks in app.py. Test non-consent, opt-out and duplicate dispatch.
- Add delivery channel: implement an outbox consumer with consent recheck, idempotency keys, provider retries and delivery status. Do not send to real customers without authorization.
- Add concurrent usage: use PostgreSQL, a queue, separate scheduler, per-user authorization and transactional outbox. Current SQLite write lock can be held during the model call; this is a known scale limitation.

## Evidence to capture before submission
- Actual hosted URL and authorized GitHub URL; verify both from evaluator's access context.
- Live benchmark JSON plus manual semantic grading (accuracy, relevance, groundedness, and prohibited claims). Record real model IDs, token counts, latency, and per-model pricing; do not report fallback results as LLM performance.
- Run python tests/evaluate.py and python tests/http_smoke.py. CI runs both upon push.
- Show actual live conversation and automatic report; a recording alone is insufficient.

## Status
Local regression and HTTP authentication smoke tests verified. Cloud hosting, paid live AI calls, real calendar booking, and external communications are not verified or implemented as live services. GitHub publication requires a repository with write access. No real leads or unsolicited communications are used.
