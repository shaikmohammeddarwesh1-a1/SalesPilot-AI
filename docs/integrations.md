# Phase 3 — Calendar interoperability and test email delivery

## Calendar
A confirmed internal booking generates an RFC 5545 .ics event, downloadable from the workspace or GET /api/leads/{id}/calendar. Import it into Google Calendar, Outlook or another compatible calendar manually. No Google Calendar API write is implemented. The event is explicitly labeled synthetic and uses UTC times, a stable UID and a 30-minute duration.

## SMTP test mode
Default DELIVERY_MODE=inbox sends nothing externally. To enable optional test delivery set DELIVERY_MODE=smtp_test, SMTP_HOST, SMTP_PORT (default 587), SMTP_FROM, SMTP_TEST_RECIPIENT and optionally SMTP_USER and SMTP_PASSWORD in the environment. Use only an inbox you own or are authorized to test. SMTP uses STARTTLS. Never commit credentials.

The scheduler transaction creates an outbox and delivery job together. A single worker claims pending jobs, rechecks current lead consent and eligible follow-up status, and sends only to the fixed test inbox. A successful SMTP acceptance is marked sent; ambiguous failures are marked review, not automatically retried. A process crash during sending may leave a job in sending; manual reconciliation is necessary. Consent may change between final check and external delivery; this implementation is suitable only for controlled synthetic testing. No exactly-once external delivery guarantee.

Booking invites are queued only on first successful booking. Follow-up and report jobs are created only when SMTP test mode is enabled, not retroactively.

## Verification
python tests/test_integrations.py runs nine offline tests for calendar export, UTC, fixed recipient, attachments, default-off mode, queue processing, opt-out and failure review. Mocked SMTP does not prove provider connectivity. No external email has been sent or calendar account modified.

## Limitations
No direct calendar provider booking API, actual customer-address delivery, real email verification or live SMTP benchmark. No external credentials are required to run the default application.
