from dataclasses import dataclass
from typing import Iterable

from evidence.models import EvidenceEvent


@dataclass(frozen=True)
class CorrelatedEvidence:
    correlation_id: str
    correlation_method: str
    events: tuple[EvidenceEvent, ...]


class EvidenceCorrelator:
    """
    Correlates runtime evidence using observable runtime identifiers.

    Experiment control metadata and ground truth are not used.
    """

    def correlate(
        self,
        events: Iterable[EvidenceEvent],
    ) -> tuple[CorrelatedEvidence, ...]:
        events = tuple(events)

        groups: dict[str, list[EvidenceEvent]] = {}

        for event in events:
            correlation_id = self._correlation_id(event)

            if correlation_id is None:
                continue

            groups.setdefault(correlation_id, []).append(event)

        results = []

        for correlation_id, grouped_events in groups.items():
            ordered_events = tuple(
                sorted(
                    grouped_events,
                    key=lambda event: event.observed_at,
                )
            )

            results.append(
                CorrelatedEvidence(
                    correlation_id=correlation_id,
                    correlation_method=self._method_name(
                        grouped_events[0]
                    ),
                    events=ordered_events,
                )
            )

        return tuple(results)

    def _correlation_id(
        self,
        event: EvidenceEvent,
    ) -> str | None:
        if event.trace_id:
            return f"trace:{event.trace_id}"

        if event.request_id:
            return f"request:{event.request_id}"

        if event.session_id:
            return f"session:{event.session_id}"

        return None

    def _method_name(
        self,
        event: EvidenceEvent,
    ) -> str:
        if event.trace_id:
            return "trace_id"

        if event.request_id:
            return "request_id"

        if event.session_id:
            return "session_id"

        return "uncorrelated"