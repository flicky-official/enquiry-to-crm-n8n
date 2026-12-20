PASTE BLOCK
Goal: public demo of web form -> n8n workflow -> mock CRM -> email alert (Mailpit), fake data only.
Built: compose file, mock CRM, hand-written workflow JSON, curl examples, demo form, README, MIT licence.
Checked: workflow JSON parses (11 nodes); server.py parses. Nothing has been run or imported.
Next: run docker compose, import the workflow, create the SMTP credential, test the four curl cases.
Unsure: image tags (n8n 2.48.8, mailpit v1.21.8), $env access in n8n expressions, node parameters.

# HANDOFF

## Goal
Runnable demo of form -> n8n -> CRM -> email alert. No real names, hosts or keys.

## Done (VERIFIED)
- Files created and committed (4 commits).
- workflows/enquiry-to-crm.json parses as JSON, 11 nodes.
- mock-crm/server.py has valid syntax (44 lines).
- Repo search found no client names, secrets or personal emails. IP matches are loopback/0.0.0.0 only.

## In progress
Nothing.

## Broken or unknown
- UNVERIFIED: workflow import into n8n 2.48.8, end-to-end behaviour, compose start-up, image tag existence, CORS from file://.
- UNVERIFIED: that `.env` is ignored via `git check-ignore` (output was empty in this session); `.gitignore` contains `.env`.
- Workflow uses $env.CRM_URL, ALERT_FROM and ALERT_TO. Compose sets N8N_BLOCK_ENV_ACCESS_IN_NODE=false for that.

## Decisions and failed approaches
- Respond to the form after the email, before CRM calls, so the CRM never blocks it.
- SMTP credential has a placeholder ID; create it by hand after import.
- Terminal is fish: `$?` fails; use `$status`.

## Git state
Branch master, 4 commits, nothing pushed, no remote.

## How to run
cp .env.example .env; docker compose up -d --build; then import the workflow, set SMTP, activate; sh examples/curl.sh valid

## Exact next step
Start the stack and import the workflow, then fix any node parameter errors n8n reports.

## Do not touch
Nothing special. Never commit .env.
