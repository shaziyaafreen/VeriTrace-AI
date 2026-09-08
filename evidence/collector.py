from dataclasses import asdict
from typing import Iterable
from uuid import uuid4

from .models import EvidenceEvent, utc_now_iso


class EvidenceCollector:
    def __init__(self):
        self._events: list[EvidenceEvent] = []

    def emit(
        self,
        *,
        producer: str,
        source_component: str,
        collection_method: str,
        event_type: str,
        observed_at: str | None = None,
        original_event_id: str | None = None,
        identity_id: str | None = None,
        identity_type: str | None = None,
        role: str | None = None,
        session_id: str | None = None,
        request_id: str | None = None,
        trace_id: str | None = None,
        agent_id: str | None = None,
        agent_run_id: str | None = None,
        agent_action: str | None = None,
        tool_name: str | None = None,
        tool_call_id: str | None = None,
        authorization_decision: str | None = None,
        api_request: str | None = None,
        retrieval_event: str | None = None,
        resource_id: str | None = None,
        resource_type: str | None = None,
        resource_classification: str | None = None,
        database_event: str | None = None,
        result=None,
        security_consequence: str | None = None,
        observation_type: str | None = None,
        integrity_reference: str | None = None,
        metadata: dict | None = None,
    ) -> EvidenceEvent:
        now = utc_now_iso()

        event = EvidenceEvent(
            event_id=f"evt_{uuid4().hex}",
            observed_at=observed_at or now,
            ingested_at=now,
            producer=producer,
            source_component=source_component,
            collection_method=collection_method,
            event_type=event_type,
            original_event_id=original_event_id,
            identity_id=identity_id,
            identity_type=identity_type,
            role=role,
            session_id=session_id,
            request_id=request_id,
            trace_id=trace_id,
            agent_id=agent_id,
            agent_run_id=agent_run_id,
            agent_action=agent_action,
            tool_name=tool_name,
            tool_call_id=tool_call_id,
            authorization_decision=authorization_decision,
            api_request=api_request,
            retrieval_event=retrieval_event,
            resource_id=resource_id,
            resource_type=resource_type,
            resource_classification=resource_classification,
            database_event=database_event,
            result=result,
            security_consequence=security_consequence,
            observation_type=observation_type,
            integrity_reference=integrity_reference,
            metadata=metadata or {},
        )

        self._events.append(event)
        return event

    def events(self) -> tuple[EvidenceEvent, ...]:
        return tuple(self._events)

    def as_dicts(self) -> list[dict]:
        return [asdict(event) for event in self._events]

    def clear(self) -> None:
        self._events.clear()

    def extend(self, events: Iterable[EvidenceEvent]) -> None:
        self._events.extend(events)