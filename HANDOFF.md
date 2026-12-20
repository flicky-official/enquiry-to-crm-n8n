PASTE BLOCK
Goal: public demo of web form -> n8n workflow -> mock CRM -> email alert (Mailpit), fake data only.
Works (tested locally, once): valid 200 + email + CRM person; duplicate keeps one person; honeypot 200 with no email; bad email 400; CRM stopped still gives 200 + email.
Setup is done by CLI (import credential, import workflow, publish); steps are in the README.
Not tested: malformed phone, missing firstName/privacy 400s, the demo form from file://, concurrent submits.
Next: test those remaining cases, then run review.

# HANDOFF

## Goal
Runnable demo of form -> n8n -> CRM -> email alert. No real names, hosts or keys.

## Done (VERIFIED this session, local stack only)
- Stack up: n8n 2.48.8, Mailpit v1.21.8, mock CRM (host port 3100).
- SMTP credential imported (id mailpitSmtp0001); workflow imported and published via CLI.
- Valid 200, mail 1, CRM 1. Duplicate 200, mail 2, CRM 1. Honeypot 200, no change. Invalid email 400, no change.
- Valid again: mail 3, CRM 1. CRM stopped: 200, mail 4, CRM empty (record lost, as documented). CRM restarted.
- Phone stored as +61412345678, marketing_opt_in true.
- README updated with VERIFIED/UNVERIFIED labels. Branch renamed to main.

## In progress
Nothing.

## Broken or unknown
- UNVERIFIED: malformed phone, missing firstName/privacy 400, absent marketing_opt_in, file:// CORS, concurrency.
- Architecture diagram restyled to dark palette (#050505, #101318, accent #6fe3f5; dashed 40% for failure/optional). VERIFIED: XML parses, rsvg-convert exits 0. Not looked at by eye this session. README has a flat-square MIT license badge (no CI badge).
- Architecture diagram is docs/architecture.svg (hand-written). The Mermaid block was removed. Not checked in GitHub's own renderer (UNVERIFIED).
- README quickstart now says 8 commands (includes import and publish) and notes the SMTP credential file is fake/local only.
- The local .env was created by copying .env.example (placeholders). Contents not read. Ignore status not confirmed with git check-ignore.

## Decisions and failed approaches
- n8n CLI (import:credentials, import:workflow, publish:workflow) needs no API key.
- Mock CRM host port is 3100 (container 3000).
- Terminal is fish: use $status, not $?.

## Git state
Branch main, nothing pushed, no remote.

## How to run
cp .env.example .env; docker compose up -d --build; run the CLI sequence from the README; sh examples/curl.sh valid

## Exact next step
Run the untested cases (malformed phone, missing fields), then update the README table.

## Do not touch
Never commit .env.
