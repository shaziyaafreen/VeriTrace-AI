import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.models import EvidenceEvent
from verification.baselines import BaselineCorrelator
from verification.evidence_conditions import (
    EvidenceConditionTransformer,
)


EXPERIMENT_DIR = Path(__file__).resolve().parent

RESULTS_PATH = (
    EXPERIMENT_DIR
    / "results"
    / "experiment-001-results.json"
)

CONDITION_NAME = (
    "shared_session_missing_trace_request"
)


def load_mixed_stream():
    with RESULTS_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    events = []
    membership = {}

    for scenario_result in data["results"]:
        scenario_file = (
            scenario_result["scenario_file"]
        )

        for event_data in scenario_result[
            "runtime_evidence"
        ]:
            event = EvidenceEvent(**event_data)

            events.append(event)

            membership[
                event.event_id
            ] = scenario_file

    return tuple(events), membership


def display_value(value):
    if value is None:
        return "-"

    return str(value)


def main():
    events, membership = load_mixed_stream()

    conditioned_events = (
        EvidenceConditionTransformer().apply(
            events,
            condition_name=CONDITION_NAME,
        )
    )

    result = BaselineCorrelator().correlate(
        conditioned_events,
        view_name="veritrace_multi_source",
    )

    print()
    print(
        "VeriTrace Relationship Group Inspection"
    )
    print(
        f"Condition: {CONDITION_NAME}"
    )
    print(
        f"Predicted groups: {len(result.groups)}"
    )
    print()

    for index, group in enumerate(
        result.groups,
        start=1,
    ):
        scenario_membership = {
            membership[event.event_id]
            for event in group.events
        }

        print("=" * 100)
        print(
            f"GROUP {index}"
            f" | events={len(group.events)}"
            f" | ground_truth={sorted(scenario_membership)}"
        )
        print("=" * 100)

        for event in group.events:
            print(
                f"{event.source_component:24}"
                f" type={event.event_type:28}"
                f" tool={display_value(event.tool_call_id):20}"
                f" identity={display_value(event.identity_id):18}"
                f" agent={display_value(event.agent_id):24}"
                f" resource={display_value(event.resource_id)}"
            )

        print()


if __name__ == "__main__":
    main()