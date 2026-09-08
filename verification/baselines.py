from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

from evidence.models import EvidenceEvent
from verification.correlation import (
    CorrelatedEvidence,
)
from verification.evidence_views import (
    EvidenceView,
    get_evidence_view,
)
from verification.relationship_correlation import (
    RelationshipAwareCorrelator,
)


DEFAULT_TIMESTAMP_WINDOW_SECONDS = 1.0


@dataclass(frozen=True)
class BaselineCorrelationResult:
    """
    Correlation output for one experimental evidence view.
    """

    view_name: str
    groups: tuple[CorrelatedEvidence, ...]
    input_event_count: int
    visible_event_count: int


class BaselineCorrelator:
    """
    Applies the correlation rules permitted by an experimental
    evidence view.

    Each method receives runtime evidence from the same execution.
    The evidence view controls which sources and relationships the
    method is allowed to use for correlation.
    """

    def __init__(
        self,
        *,
        timestamp_window_seconds: float = (
            DEFAULT_TIMESTAMP_WINDOW_SECONDS
        ),
    ):
        if timestamp_window_seconds <= 0:
            raise ValueError(
                "timestamp_window_seconds must be greater than zero."
            )

        self.timestamp_window_seconds = (
            timestamp_window_seconds
        )

        self.relationship_correlator = (
            RelationshipAwareCorrelator()
        )

    def correlate(
        self,
        events: Iterable[EvidenceEvent],
        *,
        view_name: str,
    ) -> BaselineCorrelationResult:
        all_events = tuple(events)

        view = get_evidence_view(view_name)

        visible_events = view.filter_events(
            all_events
        )

        if view.name == "timestamp_only":
            groups = self._timestamp_only(
                visible_events
            )

        elif view.name == "session_request":
            groups = self._session_request(
                visible_events
            )

        elif view.name == "timestamp_session_request":
            groups = self._timestamp_session_request(
                visible_events
            )

        elif view.name == "ai_only":
            groups = self._ai_only(
                visible_events
            )

        elif view.name == "veritrace_multi_source":
            groups = self._veritrace_multi_source(
                visible_events
            )

        else:
            raise ValueError(
                f"Unsupported evidence view: {view.name!r}"
            )

        return BaselineCorrelationResult(
            view_name=view.name,
            groups=groups,
            input_event_count=len(all_events),
            visible_event_count=len(visible_events),
        )

    def _timestamp_only(
        self,
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[CorrelatedEvidence, ...]:
        """
        Correlate solely by temporal proximity.

        No session, request, trace, identity, tool, or resource
        identifiers are used to construct the groups.
        """
        if not events:
            return ()

        ordered = sorted(
            events,
            key=lambda event: self._parse_timestamp(
                event.observed_at
            ),
        )

        groups: list[list[EvidenceEvent]] = []
        current_group: list[EvidenceEvent] = [
            ordered[0]
        ]

        previous_time = self._parse_timestamp(
            ordered[0].observed_at
        )

        for event in ordered[1:]:
            event_time = self._parse_timestamp(
                event.observed_at
            )

            gap = (
                event_time - previous_time
            ).total_seconds()

            if gap <= self.timestamp_window_seconds:
                current_group.append(event)

            else:
                groups.append(current_group)
                current_group = [event]

            previous_time = event_time

        groups.append(current_group)

        return tuple(
            CorrelatedEvidence(
                correlation_id=f"timestamp:{index}",
                correlation_method="timestamp_only",
                events=tuple(group),
            )
            for index, group in enumerate(
                groups,
                start=1,
            )
        )

    def _session_request(
        self,
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[CorrelatedEvidence, ...]:
        """
        Correlate using request_id when available, otherwise session_id.

        Trace IDs and other explicit relationships are deliberately
        ignored.
        """
        groups: dict[str, list[EvidenceEvent]] = {}

        for event in events:
            if event.request_id:
                key = f"request:{event.request_id}"

            elif event.session_id:
                key = f"session:{event.session_id}"

            else:
                continue

            groups.setdefault(
                key,
                [],
            ).append(event)

        return self._build_groups(
            groups,
            method="session_request",
        )

    def _timestamp_session_request(
        self,
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[CorrelatedEvidence, ...]:
        """
        Correlate using session/request relationships, then split
        candidate groups when events fall outside the configured
        timestamp proximity window.
        """
        candidate_groups: dict[
            str,
            list[EvidenceEvent],
        ] = {}

        for event in events:
            if event.request_id:
                key = f"request:{event.request_id}"

            elif event.session_id:
                key = f"session:{event.session_id}"

            else:
                continue

            candidate_groups.setdefault(
                key,
                [],
            ).append(event)

        results: list[CorrelatedEvidence] = []

        for key, grouped_events in candidate_groups.items():
            ordered = sorted(
                grouped_events,
                key=lambda event: self._parse_timestamp(
                    event.observed_at
                ),
            )

            temporal_groups = self._split_by_time(
                ordered
            )

            for index, temporal_group in enumerate(
                temporal_groups,
                start=1,
            ):
                results.append(
                    CorrelatedEvidence(
                        correlation_id=(
                            f"{key}:window:{index}"
                        ),
                        correlation_method=(
                            "timestamp_session_request"
                        ),
                        events=tuple(
                            temporal_group
                        ),
                    )
                )

        return tuple(results)

    def _ai_only(
        self,
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[CorrelatedEvidence, ...]:
        """
        Correlate AI-layer evidence using the strongest relationship
        available inside the permitted AI-only view.
        """
        groups: dict[str, list[EvidenceEvent]] = {}

        for event in events:
            if event.trace_id:
                key = f"trace:{event.trace_id}"

            elif event.request_id:
                key = f"request:{event.request_id}"

            elif event.session_id:
                key = f"session:{event.session_id}"

            else:
                continue

            groups.setdefault(
                key,
                [],
            ).append(event)

        return self._build_groups(
            groups,
            method="ai_only",
        )

    def _veritrace_multi_source(
        self,
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[CorrelatedEvidence, ...]:
        """
        Correlate VeriTrace multi-source runtime evidence using the
        relationship-aware deterministic correlator.

        This method can use strong relationships such as trace,
        request, and tool-call identifiers, along with combinations
        of supporting relationships including session, identity,
        agent, and resource identifiers.
        """
        return self.relationship_correlator.correlate(
            events
        )

    def _split_by_time(
        self,
        events: list[EvidenceEvent],
    ) -> list[list[EvidenceEvent]]:
        if not events:
            return []

        groups: list[list[EvidenceEvent]] = [
            [events[0]]
        ]

        previous_time = self._parse_timestamp(
            events[0].observed_at
        )

        for event in events[1:]:
            event_time = self._parse_timestamp(
                event.observed_at
            )

            gap = (
                event_time - previous_time
            ).total_seconds()

            if gap <= self.timestamp_window_seconds:
                groups[-1].append(event)

            else:
                groups.append([event])

            previous_time = event_time

        return groups

    def _build_groups(
        self,
        groups: dict[str, list[EvidenceEvent]],
        *,
        method: str,
    ) -> tuple[CorrelatedEvidence, ...]:
        results = []

        for key, events in groups.items():
            ordered_events = tuple(
                sorted(
                    events,
                    key=lambda event: (
                        self._parse_timestamp(
                            event.observed_at
                        )
                    ),
                )
            )

            results.append(
                CorrelatedEvidence(
                    correlation_id=key,
                    correlation_method=method,
                    events=ordered_events,
                )
            )

        return tuple(results)

    @staticmethod
    def _parse_timestamp(
        value: str,
    ) -> datetime:
        try:
            return datetime.fromisoformat(
                value.replace(
                    "Z",
                    "+00:00",
                )
            )

        except ValueError as exc:
            raise ValueError(
                f"Invalid evidence timestamp: {value!r}"
            ) from exc