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

## Quickstart (8 commands)

Run from the repo root. No n8n API key is needed; the import and publish steps use the CLI inside the container.

```sh
# 1-2: configure and start the stack
cp .env.example .env
docker compose up -d --build

# 3-4: import the demo SMTP credential
docker compose cp workflows/mailpit-smtp-credential.json n8n:/tmp/cred.json
docker compose exec -T n8n n8n import:credentials --input=/tmp/cred.json

# 5-6: import the workflow
docker compose cp workflows/enquiry-to-crm.json n8n:/tmp/wf.json
docker compose exec -T n8n n8n import:workflow --input=/tmp/wf.json

# 7: publish (activate) the workflow
docker compose exec -T n8n n8n publish:workflow --id=r3WFyNJ0NOy1CQZN

# 8: send a test enquiry
sh examples/curl.sh valid
```

Steps 3 to 7 were run in this order when testing. The publish command says a running n8n applies the change shortly, and in testing the webhook answered after an 8 second wait. I did not test a shorter wait (UNVERIFIED), so if step 8 fails, wait a few seconds and retry.

**Note:** `workflows/mailpit-smtp-credential.json` is a fake, local demo credential only. It points at the Mailpit container, has an empty user and password, and is not a real secret. Do not reuse it for anything else.

The SMTP credential (host `mailpit`, port `1025`, no auth, no SSL) has the fixed ID `mailpitSmtp0001`, which the workflow references.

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
| Workflow JSON was written by hand | True (then edited only to add the credential and workflow IDs) |
| Workflow imports into n8n 2.48.8 via CLI and publishes | VERIFIED (import and publish succeeded; webhook then answered) |
| docker-compose starts n8n 2.48.8, Mailpit v1.21.8 and the mock CRM; tags exist | VERIFIED (containers up, Mailpit healthy) |
| Valid enquiry: 200, one email, one CRM person | VERIFIED (once, on one machine) |
| Duplicate submit: 200, second email, still one CRM person | VERIFIED |
| Honeypot: 200, no email, no CRM record | VERIFIED |
| Invalid email: 400, no email, no CRM record | VERIFIED |
| CRM stopped: form still returns 200 and email still arrives | VERIFIED (once) |
| Phone `0412 345 678` is stored as `+61412345678`; `marketing_opt_in` true for "yes" | VERIFIED (seen in the CRM record) |
| Phone rejected/omitted when malformed; `marketing_opt_in` false when absent | UNVERIFIED, not run |
| Missing `firstName` or `privacy_acknowledged` returns 400 | UNVERIFIED, not run (only the invalid email case was run) |
| `$env.*` expressions work (ALERT_FROM/TO, CRM_URL) | VERIFIED indirectly (email sent, CRM written) |
| Demo form works from `file://` (CORS) | UNVERIFIED, not run |
| Behaviour under concurrent submits | UNVERIFIED, expected to be race-prone |

## Known limitations

- Tested only once on a single machine; no load or timing measurements were taken.
- The CRM-down test only shows the email and response are unaffected; the failed CRM call is not retried and the person is lost.
- The mock CRM forgets everything on restart.
- No authentication on the webhook or the mock CRM; local demo only.
- No rate limiting, no CAPTCHA, no retry or dead-letter handling for CRM failures.
- Duplicate check is a race-prone find-then-create.
- `allowedOrigins` is `*` for the demo; restrict it in real use.
- Australian phone assumption (+61).

## License

MIT, see `LICENSE`.
