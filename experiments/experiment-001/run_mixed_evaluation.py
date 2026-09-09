import json
import sys
from dataclasses import asdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.models import EvidenceEvent
from verification.evidence_conditions import (
    EVIDENCE_CONDITIONS,
    EvidenceConditionTransformer,
)
from verification.mixed_stream import MixedStreamEvaluator


EXPERIMENT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EXPERIMENT_DIR / "results"

INPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-results.json"
)

OUTPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-mixed-evaluation.json"
)


EVIDENCE_VIEWS = (
    "timestamp_only",
    "session_request",
    "timestamp_session_request",
    "ai_only",
    "veritrace_multi_source",
)


EVIDENCE_CONDITION_ORDER = (
    "clean",
    "shared_session",
    "missing_trace_ids",
    "delayed_events",
    "shared_session_missing_trace_request",
    "partial_source_loss_authorization",
    "partial_source_loss_database",
)


def load_results() -> dict:
    if not INPUT_RESULTS_PATH.exists():
        raise FileNotFoundError(
            f"Experiment results do not exist: "
            f"{INPUT_RESULTS_PATH}"
        )

    with INPUT_RESULTS_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(
            "Experiment results must contain "
            "a JSON object."
        )

    results = data.get("results")

    if not isinstance(results, list):
        raise ValueError(
            "Experiment results are missing "
            "the results list."
        )

    return data


def rebuild_event(event_data: dict) -> EvidenceEvent:
    return EvidenceEvent(**event_data)


def build_mixed_stream(
    experiment_results: dict,
) -> tuple[
    tuple[EvidenceEvent, ...],
    dict[str, str],
]:
    mixed_events = []
    ground_truth_membership = {}

    for result in experiment_results["results"]:
        scenario_file = result.get("scenario_file")

        if scenario_file is None:
            raise ValueError(
                "A scenario result is missing scenario_file."
            )

        runtime_evidence = result.get(
            "runtime_evidence"
        )

        if not isinstance(runtime_evidence, list):
            raise ValueError(
                f"{scenario_file} is missing "
                f"runtime_evidence."
            )

        for event_data in runtime_evidence:
            event = rebuild_event(event_data)

            if event.event_id in ground_truth_membership:
                raise ValueError(
                    f"Duplicate event ID detected: "
                    f"{event.event_id}"
                )

            mixed_events.append(event)

            ground_truth_membership[
                event.event_id
            ] = scenario_file

    return (
        tuple(mixed_events),
        ground_truth_membership,
    )


def evaluate_condition(
    original_events: tuple[EvidenceEvent, ...],
    *,
    condition_name: str,
    ground_truth_membership: dict[str, str],
) -> dict:
    transformer = EvidenceConditionTransformer()

    conditioned_events = transformer.apply(
        original_events,
        condition_name=condition_name,
    )

    evaluator = MixedStreamEvaluator(
        timestamp_window_seconds=1.0,
    )

    view_results = []

    for view_name in EVIDENCE_VIEWS:
        evaluation = evaluator.evaluate(
            conditioned_events,
            view_name=view_name,
            ground_truth_membership=(
                ground_truth_membership
            ),
        )

        view_results.append(
            asdict(evaluation)
        )

    return {
        "condition_name": condition_name,
        "description": (
            EVIDENCE_CONDITIONS[
                condition_name
            ].description
        ),
        "event_count": len(
            conditioned_events
        ),
        "evidence_views": view_results,
    }


def evaluate_all_conditions(
    events: tuple[EvidenceEvent, ...],
    ground_truth_membership: dict[str, str],
) -> list[dict]:
    results = []

    for condition_name in EVIDENCE_CONDITION_ORDER:
        results.append(
            evaluate_condition(
                events,
                condition_name=condition_name,
                ground_truth_membership=(
                    ground_truth_membership
                ),
            )
        )

    return results


def print_summary(
    condition_results: list[dict],
) -> None:
    print()
    print(
        "Experiment 001 Controlled Evidence Conditions"
    )
    print("=" * 82)

    for condition in condition_results:
        print()
        print(
            f"Condition: "
            f"{condition['condition_name']}"
        )

        print(
            f"{'View':30}"
            f"{'Groups':>8}"
            f"{'Visible':>9}"
            f"{'Coverage':>10}"
            f"{'Precision':>11}"
            f"{'Recall':>9}"
            f"{'F1':>8}"
        )

        print("-" * 82)

        for result in condition["evidence_views"]:
            metrics = result["metrics"]

            print(
                f"{result['view_name']:30}"
                f"{result['correlated_group_count']:>8}"
                f"{result['visible_event_count']:>9}"
                f"{result['source_coverage']:>10.3f}"
                f"{metrics['precision']:>11.3f}"
                f"{metrics['recall']:>9.3f}"
                f"{metrics['f1']:>8.3f}"
            )


def main() -> None:
    experiment_results = load_results()

    events, membership = build_mixed_stream(
        experiment_results
    )

    if not events:
        raise RuntimeError(
            "The mixed evidence stream is empty."
        )

    scenario_count = len(
        experiment_results["results"]
    )

    print(
        f"Loaded {len(events)} runtime events "
        f"from {scenario_count} scenario executions."
    )

    condition_results = (
        evaluate_all_conditions(
            events,
            membership,
        )
    )

    output = {
        "experiment": "experiment-001",
        "evaluation": (
            "controlled_evidence_conditions"
        ),
        "timestamp_window_seconds": 1.0,
        "scenario_count": scenario_count,
        "mixed_event_count": len(events),
        "ground_truth_membership_storage": (
            "evaluation_only"
        ),
        "evidence_conditions": (
            condition_results
        ),
    }

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT_RESULTS_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            output,
            file,
            indent=2,
        )

    print_summary(
        condition_results
    )

    print()
    print(
        f"Results written to: "
        f"{OUTPUT_RESULTS_PATH}"
    )


if __name__ == "__main__":
    main()