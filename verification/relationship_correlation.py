from dataclasses import dataclass
from typing import Iterable

from evidence.models import EvidenceEvent
from verification.correlation import CorrelatedEvidence


@dataclass(frozen=True)
class RelationshipScore:
    strong_matches: int
    supporting_matches: int

    @property
    def should_link(self) -> bool:
        return (
            self.strong_matches >= 1
            or self.supporting_matches >= 2
        )


class RelationshipAwareCorrelator:
    """
    Correlate runtime evidence using multiple independently observed
    relationships.

    Strong relationships may directly link two events.

    Supporting relationships require at least two matches so that weak
    attributes such as a shared resource or identity do not automatically
    merge unrelated executions.
    """

    STRONG_FIELDS = (
        "trace_id",
        "request_id",
        "tool_call_id",
    )

    SUPPORTING_FIELDS = (
        "session_id",
        "identity_id",
        "agent_id",
        "resource_id",
    )

    def correlate(
        self,
        events: Iterable[EvidenceEvent],
    ) -> tuple[CorrelatedEvidence, ...]:
        event_list = sorted(
            tuple(events),
            key=lambda event: event.observed_at,
        )

        groups: list[list[EvidenceEvent]] = []

        for event in event_list:
            matching_group_indexes = []

            for index, group in enumerate(groups):
                if self._matches_group(
                    event,
                    group,
                ):
                    matching_group_indexes.append(
                        index
                    )

            if not matching_group_indexes:
                groups.append([event])
                continue

            primary_index = (
                matching_group_indexes[0]
            )

            groups[primary_index].append(
                event
            )

            #
            # If one event bridges two previously separate groups,
            # merge those groups. This gives us transitive correlation.
            #
            for index in reversed(
                matching_group_indexes[1:]
            ):
                groups[primary_index].extend(
                    groups[index]
                )
                del groups[index]

        correlated = []

        for index, group in enumerate(groups):
            ordered_group = tuple(
                sorted(
                    group,
                    key=lambda event: (
                        event.observed_at,
                        event.event_id,
                    ),
                )
            )

            correlated.append(
                CorrelatedEvidence(
                    correlation_id=(
                        f"relationship_group_{index + 1}"
                    ),
                    correlation_method=(
                        "veritrace_relationship_aware"
                    ),
                    events=ordered_group,
                )
            )

        return tuple(correlated)

    def _matches_group(
        self,
        event: EvidenceEvent,
        group: list[EvidenceEvent],
    ) -> bool:
        for existing_event in group:
            score = self.score_relationship(
                event,
                existing_event,
            )

            if score.should_link:
                return True

        return False

    def score_relationship(
        self,
        first: EvidenceEvent,
        second: EvidenceEvent,
    ) -> RelationshipScore:
        strong_matches = self._count_matches(
            first,
            second,
            self.STRONG_FIELDS,
        )

        supporting_matches = (
            self._count_matches(
                first,
                second,
                self.SUPPORTING_FIELDS,
            )
        )

        return RelationshipScore(
            strong_matches=strong_matches,
            supporting_matches=supporting_matches,
        )

    @staticmethod
    def _count_matches(
        first: EvidenceEvent,
        second: EvidenceEvent,
        fields: tuple[str, ...],
    ) -> int:
        matches = 0

        for field in fields:
            first_value = getattr(
                first,
                field,
                None,
            )

            second_value = getattr(
                second,
                field,
                None,
            )

            if first_value is None:
                continue

            if second_value is None:
                continue

            if first_value == second_value:
                matches += 1

        return matches