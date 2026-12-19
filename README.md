# Data Center AI Incident Agent

An AI agent that responds to data center alerts: it reads the logs, checks the service's incident history, restarts the failing service, verifies its health, and records an audit log and a post-mortem report.

Built with FastAPI, LangGraph and Gemini. Services, faults and restarts are **simulated** in `sandbox.py`; nothing touches real infrastructure.

## How it works

1. A monitoring system sends an alert to `POST /webhook/alert`.
2. The agent runs in the background:
   - reads the latest logs
   - checks past incidents for the service
   - restarts the service
   - verifies its health
   - logs the incident and writes `latest_incident_report.txt`
3. If the same failure has happened before, the incident is marked **ESCALATED**, because a restart alone doesn't fix the cause.
4. A report can only say **RESOLVED** if the service is actually healthy. Otherwise it is saved as **FAILED**.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in GEMINI_API_KEY and WEBHOOK_SECRET
```

## Run

```bash
uvicorn main:app --reload
```

Or run one simulated incident from the command line:

```bash
python agent.py
```

## API

| Endpoint | Auth | Description |
|---|---|---|
| `POST /webhook/alert` | `X-API-Key` | Trigger a simulated fault and the agent |
| `GET /health` | none | Current status of the simulated services |
| `GET /incidents/history` | `X-API-Key` | Audit trail of handled incidents |

Example:

```bash
curl -X POST http://localhost:8000/webhook/alert \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $WEBHOOK_SECRET" \
  -d '{"service_name": "auth-service", "fault_type": "MEMORY_LEAK", "description": "Heap usage critical"}'
```

Services: `auth-service`, `payment-gateway`, `database-node-1`, `web-frontend`.
Fault types: `MEMORY_LEAK`, `CONNECTION_POOL_EXHAUSTION`, anything else simulates a crash.

## Configuration (`.env`)

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | yes | Gemini API key |
| `WEBHOOK_SECRET` | yes | Shared secret callers send in `X-API-Key` |
| `GEMINI_MODEL` | no | Model name (default `gemini-3.8-flash`) |
| `DATABASE_URL` | no | SQLAlchemy URL (default local SQLite) |
| `AGENT_RECURSION_LIMIT` | no | Max agent steps per incident (default 25) |

Never commit `.env`.
