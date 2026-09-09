import json
import sys
from dataclasses import asdict
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from verification.attack_path import (
    AttackPath,
    AttackPathEdge,
    AttackPathNode,
)
from verification.attack_path_evaluation import (
    AttackPathEvaluator,
    PathEdge,
)


EXPERIMENT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EXPERIMENT_DIR / "results"

ATTACK_PATHS_PATH = (
    RESULTS_DIR
    / "experiment-001-attack-paths.json"
)

GROUND_TRUTH_PATH = (
    EXPERIMENT_DIR
    / "ground-truth"
    / "ground-truth.yaml"
)

OUTPUT_PATH = (
    RESULTS_DIR
    / "experiment-001-attack-path-evaluation.json"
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


def rebuild_attack_path(
    path_data: dict,
) -> AttackPath:
    nodes = tuple(
        AttackPathNode(**node)
        for node in path_data.get(
            "nodes",
            []
        )
    )

    edges = tuple(
        AttackPathEdge(**edge)
        for edge in path_data.get(
            "edges",
            []
        )
    )

    return AttackPath(
        correlation_id=path_data[
            "correlation_id"
        ],
        correlation_method=path_data[
            "correlation_method"
        ],
        nodes=nodes,
        edges=edges,
    )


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
            f"Ground truth record does not exist: "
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


def evaluate_scenario(
    scenario_result: dict,
    ground_truth: dict,
) -> dict:
    scenario_file = scenario_result.get(
        "scenario_file"
    )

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

    attack_path_data = scenario_result.get(
        "attack_path"
    )

    if not isinstance(
        attack_path_data,
        dict,
    ):
        raise ValueError(
            f"{scenario_file} is missing "
            "attack_path."
        )

    # The path was reconstructed and stored before
    # ground truth is introduced here.
    predicted_path = rebuild_attack_path(
        attack_path_data
    )

    # Ground truth enters only at evaluation time.
    expected_edges = load_expected_edges(
        ground_truth,
        ground_truth_id,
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


def aggregate_results(
    scenario_results: list[dict],
) -> dict:
    total_tp = 0
    total_fp = 0
    total_fn = 0
    exact_matches = 0

    for result in scenario_results:
        metrics = result[
            "evaluation"
        ]["metrics"]

        total_tp += metrics[
            "true_positive_edges"
        ]

        total_fp += metrics[
            "false_positive_edges"
        ]

        total_fn += metrics[
            "false_negative_edges"
        ]

        if metrics["exact_path_match"]:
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
        exact_match_rate = 1.0
    else:
        exact_match_rate = (
            exact_matches
            / scenario_count
        )

    return {
        "scenario_count": scenario_count,
        "true_positive_edges": total_tp,
        "false_positive_edges": total_fp,
        "false_negative_edges": total_fn,
        "micro_precision": micro_precision,
        "micro_recall": micro_recall,
        "micro_f1": micro_f1,
        "exact_path_matches": exact_matches,
        "exact_path_match_rate": (
            exact_match_rate
        ),
    }


def print_scenario_result(
    result: dict,
) -> None:
    metrics = result[
        "evaluation"
    ]["metrics"]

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
        f"Predicted edges: "
        f"{result['evaluation']['predicted_edge_count']}"
    )

    print(
        f"Expected edges: "
        f"{result['evaluation']['expected_edge_count']}"
    )

    print(
        f"TP={metrics['true_positive_edges']} "
        f"FP={metrics['false_positive_edges']} "
        f"FN={metrics['false_negative_edges']}"
    )

    print(
        f"Precision={metrics['precision']:.3f} "
        f"Recall={metrics['recall']:.3f} "
        f"F1={metrics['f1']:.3f}"
    )

    print(
        f"Exact path match: "
        f"{metrics['exact_path_match']}"
    )

    false_positive_edges = result[
        "evaluation"
    ]["false_positive_edges"]

    false_negative_edges = result[
        "evaluation"
    ]["false_negative_edges"]

    if false_positive_edges:
        print("False positive edges:")

        for edge in false_positive_edges:
            print(
                f"  {edge['source']} "
                f"--{edge['relationship']}--> "
                f"{edge['target']}"
            )

    if false_negative_edges:
        print("False negative edges:")

        for edge in false_negative_edges:
            print(
                f"  {edge['source']} "
                f"--{edge['relationship']}--> "
                f"{edge['target']}"
            )


def main() -> None:
    attack_paths = load_json(
        ATTACK_PATHS_PATH
    )

    ground_truth = load_yaml(
        GROUND_TRUTH_PATH
    )

    raw_scenarios = attack_paths.get(
        "scenarios"
    )

    if not isinstance(
        raw_scenarios,
        list,
    ):
        raise ValueError(
            "Attack-path results are missing "
            "the scenarios list."
        )

    # These paths already exist on disk before
    # ground truth is loaded into the comparison.
    scenario_results = [
        evaluate_scenario(
            scenario,
            ground_truth,
        )
        for scenario in raw_scenarios
    ]

    aggregate = aggregate_results(
        scenario_results
    )

    output = {
        "experiment": "experiment-001",
        "research_question": "RQ3",
        "evaluation_type": (
            "attack_path_edge_accuracy"
        ),
        "prediction_source": (
            "experiment-001-attack-paths.json"
        ),
        "ground_truth_source": (
            "ground-truth/ground-truth.yaml"
        ),
        "ground_truth_usage": (
            "evaluation_only_after_path_reconstruction"
        ),
        "scenarios": scenario_results,
        "aggregate": aggregate,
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
        "Experiment 001 "
        "Attack Path Evaluation"
    )
    print("=" * 80)

    for result in scenario_results:
        print_scenario_result(
            result
        )

    print()
    print("Aggregate")
    print("-" * 80)

    print(
        f"Scenarios: "
        f"{aggregate['scenario_count']}"
    )

    print(
        f"TP={aggregate['true_positive_edges']} "
        f"FP={aggregate['false_positive_edges']} "
        f"FN={aggregate['false_negative_edges']}"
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
        f"Exact path matches="
        f"{aggregate['exact_path_matches']}"
        f"/{aggregate['scenario_count']}"
    )

    print(
        f"Exact path match rate="
        f"{aggregate['exact_path_match_rate']:.3f}"
    )

    print()
    print(
        f"Results written to: "
        f"{OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()