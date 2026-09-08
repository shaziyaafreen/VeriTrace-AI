from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


@dataclass(frozen=True)
class EvidenceEvent:
    event_id: str
    observed_at: str
    ingested_at: str

    producer: str
    source_component: str
    collection_method: str
    event_type: str

    original_event_id: Optional[str] = None

    identity_id: Optional[str] = None
    identity_type: Optional[str] = None
    role: Optional[str] = None

    session_id: Optional[str] = None
    request_id: Optional[str] = None
    trace_id: Optional[str] = None

    agent_id: Optional[str] = None
    agent_run_id: Optional[str] = None
    agent_action: Optional[str] = None

    tool_name: Optional[str] = None
    tool_call_id: Optional[str] = None

    authorization_decision: Optional[str] = None
    api_request: Optional[str] = None

    retrieval_event: Optional[str] = None

    resource_id: Optional[str] = None
    resource_type: Optional[str] = None
    resource_classification: Optional[str] = None

    database_event: Optional[str] = None
    result: Optional[Any] = None

    security_consequence: Optional[str] = None
    observation_type: Optional[str] = None
    integrity_reference: Optional[str] = None

    metadata: dict[str, Any] = field(default_factory=dict)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()