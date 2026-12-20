# enquiry-to-crm-n8n

A runnable demo of web form -> n8n workflow -> CRM -> email alert, using fake data only.

## Architecture

```mermaid
flowchart LR
  Form[Web form] --> Webhook
  Webhook --> Honeypot{_gotcha filled?}
  Honeypot -- yes --> R200a[Respond 200, stop]
  Honeypot -- no --> Validate{Valid?}
  Validate -- no --> R400[Respond 400]
  Validate -- yes --> Email[Send email to Mailpit]
  Email --> R200b[Respond 200]
  R200b --> Find[CRM: find by email]
  Find --> Missing{Missing?}
  Missing -- yes --> Create[CRM: create person]
```

## Quickstart (3 commands)

```sh
cp .env.example .env
docker compose up -d --build
sh examples/curl.sh valid
```

Then, one-off manual setup in n8n at http://localhost:5678:
1. Create the owner account.
2. Import `workflows/enquiry-to-crm.json`.
3. Create an SMTP credential (host `mailpit`, port `1025`, no auth, no SSL) and select it on the "Send email alert" node.
4. Activate the workflow.

View the email at http://localhost:8025 and the CRM at http://127.0.0.1:3100/people (`sh examples/curl.sh crm`). Open `examples/index.html` in a browser for a demo form.

## Try the failure modes

- **CRM down, email still sends:** `docker compose stop mock-crm`, then `sh examples/curl.sh valid`. Expected: 200 response and an email in Mailpit. The CRM nodes are set to continue on error and run after the response.
- **Duplicate:** run `valid` twice, then `sh examples/curl.sh crm`. Expected: one person. Both emails still send.
- **Honeypot:** `sh examples/curl.sh honeypot`. Expected: 200, no email, no CRM record.
- **Invalid email:** `sh examples/curl.sh invalid-email`. Expected: 400.

## Design decisions and tradeoffs

- **Respond after the email, before the CRM calls.** The form never waits on or fails because of the CRM. Tradeoff: a CRM failure is silent to the user and only visible in n8n execution logs.
- **Honeypot returns 200.** Bots get no signal. Tradeoff: it only stops naive bots.
- **Validation in one Code node.** Easy to read and diff. Tradeoff: the email regex is deliberately loose.
- **`marketing_opt_in` is true only for "yes", never defaulted.** Tradeoff: missing means false.
- **Phones:** leading 0 becomes +61 (Australian assumption), sent only if `+` followed by 8-15 digits; otherwise omitted, not rejected.
- **Email before CRM, find-then-create.** Tradeoff: two concurrent identical submits could create duplicates (not atomic).
- **Mock CRM is stdlib Python with in-memory storage.** Data is lost on restart.

## Status of claims

| Claim | Status |
|---|---|
| `workflows/enquiry-to-crm.json` is valid JSON (11 nodes) | VERIFIED (parsed with Python) |
| `mock-crm/server.py` has valid Python syntax | VERIFIED (parsed with `ast`) |
| Workflow was written by hand and imports into n8n 2.48.8 | UNVERIFIED, not import-tested |
| Workflow behaves as described end to end | UNVERIFIED, not executed |
| docker-compose.yml starts all services; image tags exist | UNVERIFIED, not run |
| Mock CRM endpoints work as described | UNVERIFIED, not run |
| `$env.*` access in expressions works with the compose settings | UNVERIFIED |
| Demo form works from `file://` (CORS) | UNVERIFIED |

## Known limitations

- Not import-tested or run; expect to fix node parameter details after import.
- SMTP credential must be created by hand after import (the JSON has a placeholder ID).
- No authentication on the webhook or the mock CRM; local demo only.
- No rate limiting, no CAPTCHA, no retry or dead-letter handling for CRM failures.
- Duplicate check is a race-prone find-then-create.
- `allowedOrigins` is `*` for the demo; restrict it in real use.
- Australian phone assumption (+61).

## License

MIT, see `LICENSE`.
