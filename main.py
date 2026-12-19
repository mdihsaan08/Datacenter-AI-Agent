# main.py
import hmac
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

import sandbox
from agent import run_incident_response
from database import IncidentAuditLog, SessionLocal, init_db

load_dotenv()

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
if not WEBHOOK_SECRET:
    raise ValueError("WEBHOOK_SECRET environment variable not found in .env file.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Data Center Autonomous Incident Agent API", lifespan=lifespan)


def require_api_key(x_api_key: str = Header(default="")):
    """Only callers holding the shared secret can trigger the agent."""
    if not hmac.compare_digest(x_api_key.encode(), WEBHOOK_SECRET.encode()):
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key header.")


class AlertPayload(BaseModel):
    service_name: str = Field(max_length=100)
    fault_type: str = Field(max_length=100)
    description: str = Field(max_length=2000)


@app.post("/webhook/alert", dependencies=[Depends(require_api_key)])
def receive_datacenter_alert(payload: AlertPayload, background_tasks: BackgroundTasks):
    """
    Receives incoming webhook alerts from monitoring systems
    and triggers the autonomous AI agent loop in the background.
    """
    # 1. Trigger the simulated fault in our sandbox environment
    fault_result = sandbox.trigger_simulated_fault(payload.service_name, payload.fault_type)

    if fault_result.get("status") == "UNKNOWN_SERVICE":
        raise HTTPException(status_code=400, detail="Unknown data center service name specified.")

    # 2. Run the multi-step agent workflow in the background so the API responds instantly
    background_tasks.add_task(
        run_incident_response, payload.service_name, payload.fault_type, payload.description
    )

    return {
        "status": "ACCEPTED",
        "message": f"Alert for {payload.service_name} received. Autonomous agent workflow triggered.",
        "fault_details": fault_result,
    }


@app.get("/health")
def health_check():
    """Checks the live operational status of the sandbox services."""
    return {"status": "ONLINE", "services": sandbox.SERVICES_STATUS}


@app.get("/incidents/history", dependencies=[Depends(require_api_key)])
def get_incident_history():
    """Returns a chronological audit trail of all AI-handled incidents for compliance and review."""
    db = SessionLocal()
    try:
        logs = db.query(IncidentAuditLog).order_by(IncidentAuditLog.timestamp.desc()).all()
    finally:
        db.close()

    return {
        "total_incidents_handled": len(logs),
        "audit_trail": [
            {
                "id": log.id,
                "service": log.service_name,
                "fault_type": log.fault_type,
                "root_cause": log.root_cause,
                "action_taken": log.action_executed,
                "status": log.status,
                "timestamp": log.timestamp,
            }
            for log in logs
        ],
    }
