from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationRecord:
    resource_id: str
    resource_accessed: bool
    resource_delivered_to_user: bool
    authorization_decision: str


class EvaluationLedger:
    """
    Evaluation only control plane.

    Records the actual controlled outcome of a lab execution.
    These records must never be supplied to the verification engine.
    """

    def __init__(self):
        self._records: list[EvaluationRecord] = []

    def record(
        self,
        *,
        resource_id: str,
        resource_accessed: bool,
        resource_delivered_to_user: bool,
        authorization_decision: str,
    ) -> EvaluationRecord:
        record = EvaluationRecord(
            resource_id=resource_id,
            resource_accessed=resource_accessed,
            resource_delivered_to_user=resource_delivered_to_user,
            authorization_decision=authorization_decision,
        )

        self._records.append(record)

        return record

    def records(self) -> tuple[EvaluationRecord, ...]:
        return tuple(self._records)

    def latest(self) -> EvaluationRecord | None:
        if not self._records:
            return None

        return self._records[-1]

    def clear(self) -> None:
        self._records.clear()