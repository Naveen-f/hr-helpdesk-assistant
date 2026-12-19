# HR/IT Helpdesk Assistant (watsonx Assistant + Flask)

A conversational assistant that automates common HR/IT requests: leave balance,
ticket creation and status, and password-reset guidance. The assistant is built
in watsonx Assistant and calls this Flask REST API through a custom extension.

## Run locally
```bash
pip install -r requirements.txt
python app.py            # http://localhost:5000
pytest -q                # run tests
```

Optional API key: `export HELPDESK_API_KEY=your-secret` then send `X-API-Key` header.

## Endpoints
| Method | Path | Body / Query | Purpose |
|---|---|---|---|
| GET | /health | - | Health check |
| GET | /leave/balance | `employee_id` | Leave balance |
| POST | /tickets | `employee_id, category, description` | Create ticket |
| GET | /tickets/<id> | - | Ticket status |
| POST | /password-reset | `employee_id` | Send reset link |

Sample employees: `E101`, `E102`, `E103`. Categories: `hr, it, payroll, facilities`.

## Quick test
```bash
curl "localhost:5000/leave/balance?employee_id=E101"
curl -X POST localhost:5000/tickets -H "Content-Type: application/json" \
  -d '{"employee_id":"E101","category":"it","description":"VPN not connecting"}'
```

## Deploy (free) on Render
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Add env var `HELPDESK_API_KEY` for the assistant to authenticate.

## Architecture
```
User -> watsonx Assistant (actions + conversational search)
            |  custom extension (OpenAPI, API-key auth)
            v
        Flask REST API (Render)  -> in-memory data store
```

## Assistant capabilities
- Leave balance lookup, ticket creation with confirmation, ticket status, password reset
- Input validation and graceful error handling (invalid IDs, bad input)
- Optional: policy Q&A via RAG over `docs/policies`

## Setup and demo
See `docs/WATSONX_SETUP.md` for the full build guide, and `openapi.yaml` for the API contract.

## Screenshots / Demo
(Add screenshots and a link to your demo video here.)

## Future work
- Replace the mock store with a real database and HR system integration
- Add a watsonx Orchestrate flow: raise ticket and notify manager
- Add SSO and per-user authorization
