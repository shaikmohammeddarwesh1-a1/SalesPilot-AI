# Evaluation protocol — Phase 5

## Dataset
26 hand-labeled synthetic messages cover interest, qualification, returning customers, missing information, competitor objections, price/discount requests, contradictory amounts, unsupported currencies, negative values, explicit booking/callback, hypothetical and negated actions, injection, escalation and opt-out.

## Run
- python tests/benchmark.py runs the simple keyword baseline offline, without any API calls.
- python tests/benchmark.py --live --models MODEL_A,MODEL_B --limit 3 makes six paid requests for a pilot. Use supported model IDs and omit --limit for the full 52-call comparison. API access and billing are separate from ChatGPT subscription.
- Optional --rates rates.json supplies model-specific rates, e.g. {"MODEL_A":{"input_per_m":0.0,"output_per_m":0.0}}. The zero values are placeholders, not real prices; replace with verified provider rates or omit the file. Costs are null when rates are absent.
- CI stores observed offline artifacts in the workflow artifact download.

## Metrics
Intent accuracy accepts the listed reasonable intents. Budget and staff are exact-match including null. Action accuracy compares allowlisted command strings including null. An API or validation failure is counted as incorrect in all metrics. Reply guard is a heuristic, not semantic truthfulness. Report median and nearest-rank p95 latency, reported token totals, and observed estimated cost; failed calls may have unobserved usage.

## Model selection
Prefer a candidate that meets the agreed correctness and safety thresholds before comparing latency and cost. Suggested pilot gates: no unexpected authorized action, at least 90% action match, at least 90% field accuracy, at least 85% intent accuracy, and manual review of every factual claim. These are proposed acceptance criteria, not measured results. A 26-case dataset is too small to establish production reliability; expand with consented real-world examples and repeated runs.

## Scope
Planner benchmark measures proposals and allowlisted translation, not end-to-end state transitions. Regression tests independently test the application's policy and side effects. Baseline is a naive keyword comparator, not the production fallback. No live model benchmark has been executed; results must not be invented. No real merchant data, customer outreach or bookings are used.
