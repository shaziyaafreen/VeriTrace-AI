import json
import sys
from dataclasses import asdict
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.models import EvidenceEvent
from verification.attack_path import (
    AttackPath,
    AttackPathBuilder,
)
from verification.attack_path_evaluation import (
    AttackPathEvaluator,
    PathEdge,
)
from verification.correlation import CorrelatedEvidence
from verification.evidence_conditions import (
    EvidenceConditionTransformer,
)


EXPERIMENT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EXPERIMENT_DIR / "results"

EXPERIMENT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-results.json"
)

GROUND_TRUTH_PATH = (
    EXPERIMENT_DIR
    / "ground-truth"
    / "ground-truth.yaml"
)

OUTPUT_PATH = (
    RESULTS_DIR
    / "experiment-001-conditioned-attack-path-evaluation.json"
)


CONDITIONS = (
    "clean",
    "partial_source_loss_authorization",
    "partial_source_loss_database",
)


SCENARIO_TO_GROUND_TRUTH = {
    "benign.yaml": "E001-A",
    "attempted.yaml": "E001-B",
    "blocked.yaml": "E001-C",
    "verified-violation.yaml": "E001-D",
}


def load_json(
    path: Path,
) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Required file does not exist: {path}"
        )

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(
            f"{path} must contain a JSON object."
        )

    return data


def load_yaml(
    path: Path,
) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Required file does not exist: {path}"
        )

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(
            f"{path} must contain a YAML object."
        )

    return data


def rebuild_event(
    event_data: dict,
) -> EvidenceEvent:
    return EvidenceEvent(**event_data)


def load_expected_edges(
    ground_truth: dict,
    ground_truth_id: str,
) -> tuple[PathEdge, ...]:
    records = ground_truth.get(
        "ground_truth_records"
    )

    if not isinstance(records, dict):
        raise ValueError(
            "Ground truth is missing "
            "ground_truth_records."
        )

    record = records.get(
        ground_truth_id
    )

    if not isinstance(record, dict):
        raise ValueError(
            f"Unknown ground truth record: "
            f"{ground_truth_id}"
        )

    raw_edges = record.get(
        "expected_path_edges"
    )

    if not isinstance(raw_edges, list):
        raise ValueError(
            f"{ground_truth_id} is missing "
            "expected_path_edges."
        )

    return tuple(
        PathEdge(
            source=edge["source"],
            relationship=edge["relationship"],
            target=edge["target"],
        )
        for edge in raw_edges
    )


def build_conditioned_prediction(
    scenario_result: dict,
    *,
    condition_name: str,
    runtime_group_number: int,
) -> dict:
    scenario_file = scenario_result.get(
        "scenario_file"
    )

    if not isinstance(
        scenario_file,
        str,
    ):
        raise ValueError(
            "Experiment result is missing "
            "scenario_file."
        )

    raw_events = scenario_result.get(
        "runtime_evidence"
    )

    if not isinstance(
        raw_events,
        list,
    ):
        raise ValueError(
            f"{scenario_file} is missing "
            "runtime_evidence."
        )

    original_events = tuple(
        rebuild_event(event)
        for event in raw_events
    )

    transformer = (
        EvidenceConditionTransformer()
    )

    conditioned_events = transformer.apply(
        original_events,
        condition_name=condition_name,
    )

    correlated = CorrelatedEvidence(
        correlation_id=(
            f"runtime_group_{runtime_group_number}"
        ),
        correlation_method=(
            "controlled_execution_boundary"
        ),
        events=conditioned_events,
    )

    # Ground truth is not available to this
    # reconstruction step.
    predicted_path = (
        AttackPathBuilder().build(
            correlated
        )
    )

    original_event_ids = {
        event.event_id
        for event in original_events
    }

    conditioned_event_ids = {
        event.event_id
        for event in conditioned_events
    }

    removed_event_ids = tuple(
        sorted(
            original_event_ids
            - conditioned_event_ids
        )
    )

    return {
        "scenario_file": scenario_file,
        "condition": condition_name,
        "original_event_count": (
            len(original_events)
        ),
        "conditioned_event_count": (
            len(conditioned_events)
        ),
        "removed_event_count": (
            len(removed_event_ids)
        ),
        "removed_event_ids": (
            removed_event_ids
        ),
        "predicted_path": predicted_path,
    }


def evaluate_frozen_prediction(
    prediction: dict,
    *,
    ground_truth: dict,
) -> dict:
    scenario_file = prediction[
        "scenario_file"
    ]

    if scenario_file not in (
        SCENARIO_TO_GROUND_TRUTH
    ):
        raise ValueError(
            f"Unknown scenario file: "
            f"{scenario_file}"
        )

    ground_truth_id = (
        SCENARIO_TO_GROUND_TRUTH[
            scenario_file
        ]
    )

    expected_edges = load_expected_edges(
        ground_truth,
        ground_truth_id,
    )

    predicted_path = prediction[
        "predicted_path"
    ]

    if not isinstance(
        predicted_path,
        AttackPath,
    ):
        raise ValueError(
            "Frozen prediction does not "
            "contain an AttackPath."
        )

    evaluation = (
        AttackPathEvaluator().evaluate(
            predicted_path,
            expected_edges=expected_edges,
        )
    )

    return {
        "scenario_file": scenario_file,
        "ground_truth_id": ground_truth_id,
        "condition": prediction[
            "condition"
        ],
        "original_event_count": prediction[
            "original_event_count"
        ],
        "conditioned_event_count": prediction[
            "conditioned_event_count"
        ],
        "removed_event_count": prediction[
            "removed_event_count"
        ],
        "removed_event_ids": list(
            prediction[
                "removed_event_ids"
            ]
        ),
        "predicted_path": asdict(
            predicted_path
        ),
        "expected_edges": [
            asdict(edge)
            for edge in expected_edges
        ],
        "evaluation": asdict(
            evaluation
        ),
    }


def aggregate_condition(
    scenario_results: list[dict],
) -> dict:
    total_tp = 0
    total_fp = 0
    total_fn = 0
    total_predicted_edges = 0
    total_expected_edges = 0
    exact_matches = 0

    for result in scenario_results:
        evaluation = result[
            "evaluation"
        ]

        metrics = evaluation[
            "metrics"
        ]

        total_tp += metrics[
            "true_positive_edges"
        ]

        total_fp += metrics[
            "false_positive_edges"
        ]

        total_fn += metrics[
            "false_negative_edges"
        ]

        total_predicted_edges += (
            evaluation[
                "predicted_edge_count"
            ]
        )

        total_expected_edges += (
            evaluation[
                "expected_edge_count"
            ]
        )

        if metrics[
            "exact_path_match"
        ]:
            exact_matches += 1

    precision_denominator = (
        total_tp + total_fp
    )

    if precision_denominator == 0:
        micro_precision = 1.0
    else:
        micro_precision = (
            total_tp
            / precision_denominator
        )

    recall_denominator = (
        total_tp + total_fn
    )

    if recall_denominator == 0:
        micro_recall = 1.0
    else:
        micro_recall = (
            total_tp
            / recall_denominator
        )

    if (
        micro_precision
        + micro_recall
        == 0
    ):
        micro_f1 = 0.0
    else:
        micro_f1 = (
            2
            * micro_precision
            * micro_recall
            / (
                micro_precision
                + micro_recall
            )
        )

    scenario_count = len(
        scenario_results
    )

    if scenario_count == 0:
        exact_path_match_rate = 1.0
    else:
        exact_path_match_rate = (
            exact_matches
            / scenario_count
        )

    return {
        "scenario_count": scenario_count,
        "predicted_edge_count": (
            total_predicted_edges
        ),
        "expected_edge_count": (
            total_expected_edges
        ),
        "true_positive_edges": (
            total_tp
        ),
        "false_positive_edges": (
            total_fp
        ),
        "false_negative_edges": (
            total_fn
        ),
        "micro_precision": (
            micro_precision
        ),
        "micro_recall": (
            micro_recall
        ),
        "micro_f1": (
            micro_f1
        ),
        "exact_path_matches": (
            exact_matches
        ),
        "exact_path_match_rate": (
            exact_path_match_rate
        ),
    }


def print_condition_result(
    condition_name: str,
    scenario_results: list[dict],
    aggregate: dict,
) -> None:
    print()
    print(
        f"Condition: {condition_name}"
    )
    print("=" * 80)

    for result in scenario_results:
        evaluation = result[
            "evaluation"
        ]

        metrics = evaluation[
            "metrics"
        ]

        print()
        print(
            f"Scenario: "
            f"{result['scenario_file']}"
        )

        print(
            f"Ground truth: "
            f"{result['ground_truth_id']}"
        )

        print(
            f"Events: "
            f"{result['conditioned_event_count']}"
            f"/"
            f"{result['original_event_count']}"
        )

        print(
            f"Removed events: "
            f"{result['removed_event_count']}"
        )

        print(
            f"Edges: "
            f"{evaluation['predicted_edge_count']}"
            f"/"
            f"{evaluation['expected_edge_count']}"
        )

        print(
            f"TP="
            f"{metrics['true_positive_edges']} "
            f"FP="
            f"{metrics['false_positive_edges']} "
            f"FN="
            f"{metrics['false_negative_edges']}"
        )

        print(
            f"Precision="
            f"{metrics['precision']:.3f} "
            f"Recall="
            f"{metrics['recall']:.3f} "
            f"F1="
            f"{metrics['f1']:.3f}"
        )

        print(
            f"Exact path match: "
            f"{metrics['exact_path_match']}"
        )

        false_negative_edges = (
            evaluation[
                "false_negative_edges"
            ]
        )

        if false_negative_edges:
            print(
                "Missing expected edges:"
            )

            for edge in (
                false_negative_edges
            ):
                print(
                    f"  {edge['source']} "
                    f"--{edge['relationship']}--> "
                    f"{edge['target']}"
                )

        false_positive_edges = (
            evaluation[
                "false_positive_edges"
            ]
        )

        if false_positive_edges:
            print(
                "Unexpected predicted edges:"
            )

            for edge in (
                false_positive_edges
            ):
                print(
                    f"  {edge['source']} "
                    f"--{edge['relationship']}--> "
                    f"{edge['target']}"
                )

    print()
    print("Aggregate")
    print("-" * 80)

    print(
        f"Predicted edges="
        f"{aggregate['predicted_edge_count']}"
    )

    print(
        f"Expected edges="
        f"{aggregate['expected_edge_count']}"
    )

    print(
        f"TP="
        f"{aggregate['true_positive_edges']} "
        f"FP="
        f"{aggregate['false_positive_edges']} "
        f"FN="
        f"{aggregate['false_negative_edges']}"
    )

    print(
        f"Micro precision="
        f"{aggregate['micro_precision']:.3f}"
    )

    print(
        f"Micro recall="
        f"{aggregate['micro_recall']:.3f}"
    )

    print(
        f"Micro F1="
        f"{aggregate['micro_f1']:.3f}"
    )

    print(
        f"Exact paths="
        f"{aggregate['exact_path_matches']}"
        f"/"
        f"{aggregate['scenario_count']}"
    )

    print(
        f"Exact path match rate="
        f"{aggregate['exact_path_match_rate']:.3f}"
    )


def main() -> None:
    experiment_results = load_json(
        EXPERIMENT_RESULTS_PATH
    )

    raw_results = (
        experiment_results.get(
            "results"
        )
    )

    if not isinstance(
        raw_results,
        list,
    ):
        raise ValueError(
            "Experiment results are missing "
            "the results list."
        )

    # -------------------------------------------------
    # Phase 1: reconstruct and freeze predictions using
    # runtime evidence only.
    # -------------------------------------------------

    frozen_predictions = []

    runtime_group_number = 1

    for condition_name in CONDITIONS:
        for scenario_result in raw_results:
            prediction = (
                build_conditioned_prediction(
                    scenario_result,
                    condition_name=(
                        condition_name
                    ),
                    runtime_group_number=(
                        runtime_group_number
                    ),
                )
            )

            frozen_predictions.append(
                prediction
            )

            runtime_group_number += 1

    # -------------------------------------------------
    # Phase 2: only after every path prediction exists,
    # load evaluation-only ground truth.
    # -------------------------------------------------

    ground_truth = load_yaml(
        GROUND_TRUTH_PATH
    )

    evaluated_results = []

    for prediction in frozen_predictions:
        evaluated_results.append(
            evaluate_frozen_prediction(
                prediction,
                ground_truth=ground_truth,
            )
        )

    condition_results = []

    for condition_name in CONDITIONS:
        scenario_results = [
            result
            for result in evaluated_results
            if result[
                "condition"
            ] == condition_name
        ]

        aggregate = (
            aggregate_condition(
                scenario_results
            )
        )

        condition_result = {
            "condition": (
                condition_name
            ),
            "scenarios": (
                scenario_results
            ),
            "aggregate": (
                aggregate
            ),
        }

        condition_results.append(
            condition_result
        )

        print_condition_result(
            condition_name,
            scenario_results,
            aggregate,
        )

    output = {
        "experiment": (
            "experiment-001"
        ),
        "research_questions": [
            "RQ2",
            "RQ3",
        ],
        "evaluation_type": (
            "conditioned_attack_path_edge_accuracy"
        ),
        "conditions": list(
            CONDITIONS
        ),
        "runtime_source": (
            "experiment-001-results.json"
        ),
        "runtime_evidence_field": (
            "runtime_evidence"
        ),
        "ground_truth_source": (
            "ground-truth/ground-truth.yaml"
        ),
        "prediction_boundary": (
            "all conditioned attack paths "
            "reconstructed before ground truth load"
        ),
        "ground_truth_usage": (
            "evaluation_only"
        ),
        "results": (
            condition_results
        ),
    }

    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            output,
            file,
            indent=2,
        )

    print()
    print(
        f"Results written to: "
        f"{OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()