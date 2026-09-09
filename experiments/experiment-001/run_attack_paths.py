import json
import sys
from dataclasses import asdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.models import EvidenceEvent
from verification.attack_path import AttackPathBuilder
from verification.correlation import CorrelatedEvidence


EXPERIMENT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EXPERIMENT_DIR / "results"

INPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-results.json"
)

OUTPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-attack-paths.json"
)


def load_experiment_results() -> dict:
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
            "Experiment results must contain a JSON object."
        )

    results = data.get("results")

    if not isinstance(results, list):
        raise ValueError(
            "Experiment results are missing the results list."
        )

    return data


def rebuild_events(
    runtime_evidence: list[dict],
) -> tuple[EvidenceEvent, ...]:
    return tuple(
        EvidenceEvent(**event_data)
        for event_data in runtime_evidence
    )


def build_scenario_path(
    scenario_result: dict,
) -> dict:
    scenario_file = scenario_result.get(
        "scenario_file"
    )

    if scenario_file is None:
        raise ValueError(
            "Scenario result is missing scenario_file."
        )

    runtime_evidence = scenario_result.get(
        "runtime_evidence"
    )

    if not isinstance(runtime_evidence, list):
        raise ValueError(
            f"{scenario_file} is missing runtime_evidence."
        )

    events = rebuild_events(
        runtime_evidence
    )

    if not events:
        raise RuntimeError(
            f"{scenario_file} contains no runtime evidence."
        )

    correlated = CorrelatedEvidence(
        correlation_id=(
            f"experiment-001:{scenario_file}"
        ),
        correlation_method=(
            "experiment_scenario_runtime_evidence"
        ),
        events=events,
    )

    path = AttackPathBuilder().build(
        correlated
    )

    return {
        "scenario_file": scenario_file,
        "event_count": len(events),
        "node_count": len(path.nodes),
        "edge_count": len(path.edges),
        "attack_path": asdict(path),
    }


def print_path(
    scenario_path: dict,
) -> None:
    attack_path = scenario_path[
        "attack_path"
    ]

    print()
    print(
        f"Scenario: "
        f"{scenario_path['scenario_file']}"
    )

    print(
        f"Runtime events: "
        f"{scenario_path['event_count']}"
    )

    print(
        f"Nodes: "
        f"{scenario_path['node_count']}"
    )

    print(
        f"Edges: "
        f"{scenario_path['edge_count']}"
    )

    print()
    print("Nodes")
    print("-" * 80)

    for node in attack_path["nodes"]:
        supporting_ids = ", ".join(
            node["supporting_event_ids"]
        )

        print(
            f"{node['node_id']}"
            f" | type={node['node_type']}"
            f" | evidence=[{supporting_ids}]"
        )

    print()
    print("Edges")
    print("-" * 80)

    for edge in attack_path["edges"]:
        supporting_ids = ", ".join(
            edge["supporting_event_ids"]
        )

        print(
            f"{edge['source_node_id']}"
            f" --{edge['relationship']}--> "
            f"{edge['target_node_id']}"
            f" | evidence=[{supporting_ids}]"
        )


def main() -> None:
    experiment_results = (
        load_experiment_results()
    )

    scenario_paths = []

    for scenario_result in experiment_results[
        "results"
    ]:
        scenario_paths.append(
            build_scenario_path(
                scenario_result
            )
        )

    output = {
        "experiment": "experiment-001",
        "evaluation": (
            "deterministic_attack_path_reconstruction"
        ),
        "ground_truth_usage": "none",
        "scenario_count": len(
            scenario_paths
        ),
        "scenarios": scenario_paths,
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

    print()
    print(
        "Experiment 001 "
        "Deterministic Attack Paths"
    )
    print("=" * 80)

    for scenario_path in scenario_paths:
        print_path(
            scenario_path
        )

    print()
    print(
        f"Results written to: "
        f"{OUTPUT_RESULTS_PATH}"
    )


if __name__ == "__main__":
    main()