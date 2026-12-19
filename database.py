# database.py
import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

# Default to a local SQLite database for easy testing,
# or set DATABASE_URL in .env, e.g. postgresql://user:password@localhost:5432/agent_db
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./datacenter_audit.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class IncidentAuditLog(Base):
    __tablename__ = "incident_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String, index=True)
    fault_type = Column(String)
    root_cause = Column(Text)
    action_executed = Column(String)
    status = Column(String, default="RESOLVED")
    timestamp = Column(DateTime, default=utc_now)


def init_db():
    """Create tables. Called once at startup, not on every request."""
    Base.metadata.create_all(bind=engine)
