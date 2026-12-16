# Phase 1 — Structured sales decision planner

The conversational model returns a typed proposal, not an executable command. Its fields include intent, budget, staff, verbatim evidence for each number, explicit action evidence, timestamp and a proposed reply. The backend validates the schema and checks that extracted evidence occurs in the current user turn. It conservatively rejects ambiguous numeric evidence, unsupported currencies and unknown actions.

The model may propose booking, callback or escalation. A server allowlist accepts only explicit supported request patterns; booking and callback timestamps must be supplied by the customer and include a timezone. Existing business policies enforce consent, qualified status, future time and duplicate-safe booking. The original customer message remains in the CRM even when a proposed action is translated into an internal command.

Remote planning runs before the SQLite write transaction. State is reloaded under a write lock and critical fields are compared with the snapshot; stale proposals are discarded. Consent and direct policy commands do not depend on the model. Failure falls back to the deterministic workflow.

## Evidence and limits

- The CI suite includes mocked-model integration and validation tests. These are not evidence of live model accuracy.
- Structured output is implemented through the Chat Completions JSON schema interface; availability depends on the configured model.
- The planner does not execute arbitrary APIs or grant discounts.
- No natural-language date guessing, currency conversion or unsupported side effects are permitted.
- Verbatim evidence is a necessary but insufficient semantic guard; negation, contradictory clauses and prompt injection remain evaluation targets.
- The legacy live benchmark harness measures the original wording adapter; a dedicated planner benchmark is still required.
- No deployment or paid model call has been verified.
