from dataclasses import dataclass
from typing import Iterable

from evidence.models import EvidenceEvent


@dataclass(frozen=True)
class EvidenceView:
    """
    Defines the runtime evidence and correlation relationships available
    to one experimental method.

    Ground truth and experiment-control metadata are never part of an
    EvidenceView.
    """

    name: str
    description: str
    correlation_fields: tuple[str, ...]
    included_source_components: tuple[str, ...] | None = None

    def filter_events(
        self,
        events: Iterable[EvidenceEvent],
    ) -> tuple[EvidenceEvent, ...]:
        events = tuple(events)

        if self.included_source_components is None:
            return events

        allowed = set(self.included_source_components)

        return tuple(
            event
            for event in events
            if event.source_component in allowed
        )


EVIDENCE_VIEWS: dict[str, EvidenceView] = {
    "timestamp_only": EvidenceView(
        name="timestamp_only",
        description=(
            "Multi-source runtime evidence correlated using "
            "event timestamps only."
        ),
        correlation_fields=(
            "observed_at",
        ),
    ),

    "session_request": EvidenceView(
        name="session_request",
        description=(
            "Multi-source runtime evidence correlated using "
            "session and request identifiers."
        ),
        correlation_fields=(
            "session_id",
            "request_id",
        ),
    ),

    "timestamp_session_request": EvidenceView(
        name="timestamp_session_request",
        description=(
            "Multi-source runtime evidence correlated using timestamps, "
            "session identifiers, and request identifiers."
        ),
        correlation_fields=(
            "observed_at",
            "session_id",
            "request_id",
        ),
    ),

    "ai_only": EvidenceView(
        name="ai_only",
        description=(
            "AI-layer runtime evidence without authorization, API, "
            "or protected-resource evidence."
        ),
        correlation_fields=(
            "session_id",
            "request_id",
            "trace_id",
        ),
        included_source_components=(
            "ai_application",
            "agent_runtime",
        ),
    ),

    "veritrace_multi_source": EvidenceView(
        name="veritrace_multi_source",
        description=(
            "Full multi-source runtime evidence with explicit runtime "
            "relationships across identity, requests, traces, tools, "
            "authorization, APIs, and protected resources."
        ),
        correlation_fields=(
            "identity_id",
            "session_id",
            "request_id",
            "trace_id",
            "tool_call_id",
            "resource_id",
        ),
    ),
}


def get_evidence_view(name: str) -> EvidenceView:
    try:
        return EVIDENCE_VIEWS[name]
    except KeyError as exc:
        raise ValueError(
            f"Unknown evidence view: {name!r}"
        ) from exc