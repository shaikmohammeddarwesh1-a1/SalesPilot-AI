# Reviewer guide | SalesPilot AI

**Candidate:** Shaik Mohammed Darwesh, NIT Agartala  
**Assignment:** FDE 2026–27

## 60-second overview
SalesPilot is a synthetic merchant-acquisition sandbox for an independent Shopify India sales workflow. It combines structured AI proposals, deterministic business policies, persistent CRM memory, consent-aware follow-ups, internal demo booking, a decision audit and sales analytics. It is not affiliated with Shopify.

## Start
Clone this repository, run python app.py (Python 3.10+), and open http://localhost:8000. No third-party package or API key is required for the offline demonstration. The interface explicitly identifies offline fallback. Configure an authorized API key and available model ID to exercise live structured planning.

## Evidence
The verified Phase 5 workflow passed 61 regression tests plus HTTP smoke testing: https://github.com/shaikmohammeddarwesh1-a1/SalesPilot-AI/actions/runs/49769506377. The latest workflow is linked in the README. CI artifacts include offline results and the simple keyword baseline. The benchmark dataset has 26 hand-labeled synthetic prompts; live paid calls have not been completed.

## Demonstrate
Create a consented synthetic lead; use the offline qualification quick prompt; compare Wix; request a discount; inspect the score and audit; simulate a model failure; book an internal demo; export the calendar file. Use a second lead for opt-out and scheduler checks.

## Technical interview
Explain the distinction between a model proposal and an authorized action, why model inference is outside the SQLite write lock, how stale state and request IDs protect effects, and why the readiness score is a heuristic. Explain the limitations of the output guard, external test delivery and free hosting.

## Submission limitations
No externally hosted backend URL, live model benchmark, real calendar API booking or real merchant delivery is claimed. The dashboard preview in README is an illustration. No comparative hiring outcome or real business uplift is claimed. The application is a synthetic single-instance prototype, not a production service.
