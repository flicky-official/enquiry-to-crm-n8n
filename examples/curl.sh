#!/bin/sh
# Example requests. Fake data only. Run one at a time: sh examples/curl.sh valid
URL="http://localhost:5678/webhook/enquiry"

case "$1" in
  valid|duplicate)
    # "duplicate": run it twice; the CRM should still hold one person.
    curl -i -X POST "$URL" -H "Content-Type: application/json" -d '{
      "firstName": "Jane", "lastName": "Citizen", "email": "jane.citizen@example.com",
      "phone": "0412 345 678", "message": "Hello, this is a demo enquiry.",
      "privacy_acknowledged": "yes", "marketing_opt_in": "yes"
    }'
    ;;
  honeypot)
    # Expect 200, no email, no CRM record.
    curl -i -X POST "$URL" -H "Content-Type: application/json" -d '{
      "firstName": "Bot", "email": "bot@example.com",
      "privacy_acknowledged": "yes", "_gotcha": "i am a bot"
    }'
    ;;
  invalid-email)
    # Expect 400.
    curl -i -X POST "$URL" -H "Content-Type: application/json" -d '{
      "firstName": "Jane", "email": "not-an-email", "privacy_acknowledged": "yes"
    }'
    ;;
  crm)
    curl -s "http://127.0.0.1:3100/people"
    ;;
  *)
    echo "usage: sh examples/curl.sh valid|duplicate|honeypot|invalid-email|crm"
    ;;
esac
echo
