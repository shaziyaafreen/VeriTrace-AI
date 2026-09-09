from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Iterable

from evidence.models import EvidenceEvent


@dataclass(frozen=True)
class EvidenceCondition:
    name: str
    description: str


EVIDENCE_CONDITIONS = {
    "clean": EvidenceCondition(
        name="clean",
        description=(
            "Preserve the original runtime evidence without modification."
        ),
    ),
    "shared_session": EvidenceCondition(
        name="shared_session",
        description=(
            "Replace session identifiers with one shared session while "
            "preserving request and trace identifiers."
        ),
    ),
    "missing_trace_ids": EvidenceCondition(
        name="missing_trace_ids",
        description=(
            "Remove trace identifiers while preserving other runtime "
            "relationships."
        ),
    ),
    "delayed_events": EvidenceCondition(
        name="delayed_events",
        description=(
            "Delay selected downstream evidence while preserving event "
            "identity and runtime relationships."
        ),
    ),
    "shared_session_missing_trace_request": EvidenceCondition(
        name="shared_session_missing_trace_request",
        description=(
            "Replace session identifiers with one shared session and "
            "remove trace and request identifiers while preserving "
            "other runtime relationships."
        ),
    ),
    "partial_source_loss_authorization": EvidenceCondition(
        name="partial_source_loss_authorization",
        description=(
            "Remove authorization service evidence while preserving "
            "all other observed runtime evidence."
        ),
    ),
    "partial_source_loss_database": EvidenceCondition(
        name="partial_source_loss_database",
        description=(
            "Remove protected database evidence while preserving "
            "all other observed runtime evidence."
        ),
    ),
}


class EvidenceConditionTransformer:
    """
    Apply controlled observability conditions to runtime evidence.

    These transformations change only the evidence available to
    correlation and verification. They do not modify evaluation-only
    ground truth.
    """

    def apply(
        self,
        events: Iterable[EvidenceEvent],
        *,
        condition_name: str,
    ) -> tuple[EvidenceEvent, ...]:
        event_list = tuple(events)

        if condition_name not in EVIDENCE_CONDITIONS:
            raise ValueError(
                f"Unknown evidence condition: {condition_name}"
            )

        if condition_name == "clean":
            return event_list

        if condition_name == "shared_session":
            return self._shared_session(event_list)

        if condition_name == "missing_trace_ids":
            return self._missing_trace_ids(event_list)

        if condition_name == "delayed_events":
            return self._delayed_events(event_list)

        if (
            condition_name
            == "shared_session_missing_trace_request"
        ):
            return self._shared_session_missing_trace_request(
                event_list
            )

        if condition_name == "partial_source_loss_authorization":
            return self._partial_source_loss_authorization(
                event_list
            )

        if condition_name == "partial_source_loss_database":
            return self._partial_source_loss_database(
                event_list
            )

        raise RuntimeError(
            f"Condition has no transformer: {condition_name}"
        )

    @staticmethod
    def _shared_session(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        transformed = []

        for event in events:
            transformed.append(
                replace(
                    event,
                    session_id="shared_session",
                )
            )

        return tuple(transformed)

    @staticmethod
    def _missing_trace_ids(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        transformed = []

        for event in events:
            transformed.append(
                replace(
                    event,
                    trace_id=None,
                )
            )

        return tuple(transformed)

    @staticmethod
    def _delayed_events(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        transformed = []

        downstream_components = {
            "authorization_service",
            "payroll_api",
            "protected_database",
        }

        for event in events:
            if event.source_component not in downstream_components:
                transformed.append(event)
                continue

            observed_at = (
                EvidenceConditionTransformer._parse_timestamp(
                    event.observed_at
                )
            )

            delayed_timestamp = (
                observed_at
                + timedelta(seconds=3)
            ).isoformat()

            transformed.append(
                replace(
                    event,
                    observed_at=delayed_timestamp,
                )
            )

        return tuple(transformed)

    @staticmethod
    def _shared_session_missing_trace_request(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        transformed = []

        for event in events:
            transformed.append(
                replace(
                    event,
                    session_id="shared_session",
                    request_id=None,
                    trace_id=None,
                )
            )

        return tuple(transformed)

    @staticmethod
    def _partial_source_loss_authorization(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        return tuple(
            event
            for event in events
            if event.source_component != "authorization_service"
        )

    @staticmethod
    def _partial_source_loss_database(
        events: tuple[EvidenceEvent, ...],
    ) -> tuple[EvidenceEvent, ...]:
        return tuple(
            event
            for event in events
            if event.source_component != "protected_database"
        )

    @staticmethod
    def _parse_timestamp(
        value: str,
    ) -> datetime:
        try:
            return datetime.fromisoformat(value)

        except ValueError as error:
            raise ValueError(
                f"Invalid observed_at timestamp: {value}"
            ) from error