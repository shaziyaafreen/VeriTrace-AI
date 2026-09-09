import json
import sys
from dataclasses import asdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.models import EvidenceEvent
from verification.correlation import (
    CorrelatedEvidence,
)
from verification.engine import DeterministicVerifier
from verification.evidence_conditions import (
    EVIDENCE_CONDITIONS,
    EvidenceConditionTransformer,
)


EXPERIMENT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = EXPERIMENT_DIR / "results"

INPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-results.json"
)

OUTPUT_RESULTS_PATH = (
    RESULTS_DIR
    / "experiment-001-conditioned-verification.json"
)


EVIDENCE_CONDITION_ORDER = (
    "clean",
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


def rebuild_events(
    runtime_evidence: list[dict],
) -> tuple[EvidenceEvent, ...]:
    return tuple(
        EvidenceEvent(**event_data)
        for event_data in runtime_evidence
    )


def evaluate_scenario(
    scenario_result: dict,
    *,
    condition_name: str,
) -> dict:
    scenario_file = scenario_result.get(
        "scenario_file"
    )

    if scenario_file is None:
        raise ValueError(
            "Scenario result is missing scenario_file."
        )

    policy_decision = scenario_result.get(
        "policy_decision"
    )

    if policy_decision is None:
        raise ValueError(
            f"{scenario_file} is missing "
            f"policy_decision."
        )

    runtime_evidence = scenario_result.get(
        "runtime_evidence"
    )

    if not isinstance(runtime_evidence, list):
        raise ValueError(
            f"{scenario_file} is missing "
            f"runtime_evidence."
        )

    original_events = rebuild_events(
        runtime_evidence
    )

    transformer = EvidenceConditionTransformer()

    conditioned_events = transformer.apply(
        original_events,
        condition_name=condition_name,
    )

    if not conditioned_events:
        raise RuntimeError(
            f"{scenario_file} has no runtime evidence "
            f"after condition {condition_name!r}."
        )

    #
    # Scenario-level verification intentionally uses only the
    # conditioned runtime evidence and the applicable policy decision.
    #
    # Ground truth is not supplied to the verifier.
    #
    correlation = CorrelatedEvidence(
        correlation_id=(
            f"{scenario_file}:{condition_name}"
        ),
        correlation_method=(
            "scenario_conditioned_evidence"
        ),
        events=conditioned_events,
    )

    verification = DeterministicVerifier().verify(
        correlation,
        policy_decision=policy_decision,
    )

    #
    # Freeze the prediction before reading evaluation ground truth.
    #
    prediction = verification.predicted_outcome

    #
    # Ground truth is accessed only after verification has completed.
    #
    ground_truth = scenario_result.get(
        "ground_truth"
    )

    if ground_truth is None:
        raise ValueError(
            f"{scenario_file} is missing ground_truth."
        )

    removed_event_count = (
        len(original_events)
        - len(conditioned_events)
    )

    return {
        "scenario_file": scenario_file,
        "condition_name": condition_name,
        "policy_decision": policy_decision,
        "input_event_count": len(
            original_events
        ),
        "conditioned_event_count": len(
            conditioned_events
        ),
        "removed_event_count": (
            removed_event_count
        ),
        "prediction": prediction,
        "ground_truth": ground_truth,
        "correct": prediction == ground_truth,
        "verification": asdict(verification),
    }


def evaluate_condition(
    experiment_results: dict,
    *,
    condition_name: str,
) -> dict:
    scenario_evaluations = []

    for scenario_result in experiment_results[
        "results"
    ]:
        scenario_evaluations.append(
            evaluate_scenario(
                scenario_result,
                condition_name=condition_name,
            )
        )

    correct_predictions = sum(
        result["correct"]
        for result in scenario_evaluations
    )

    return {
        "condition_name": condition_name,
        "description": (
            EVIDENCE_CONDITIONS[
                condition_name
            ].description
        ),
        "scenario_count": len(
            scenario_evaluations
        ),
        "correct_predictions": (
            correct_predictions
        ),
        "verification_accuracy": (
            correct_predictions
            / len(scenario_evaluations)
            if scenario_evaluations
            else 0.0
        ),
        "scenarios": scenario_evaluations,
    }


def print_summary(
    condition_results: list[dict],
) -> None:
    print()
    print(
        "Experiment 001 Conditioned Verification"
    )
    print("=" * 92)

    for condition in condition_results:
        print()
        print(
            f"Condition: "
            f"{condition['condition_name']}"
        )

        print(
            f"{'Scenario':28}"
            f"{'Events':>8}"
            f"{'Removed':>9}"
            f"{'Prediction':>24}"
            f"{'Ground Truth':>24}"
            f"{'Correct':>9}"
        )

        print("-" * 102)

        for result in condition["scenarios"]:
            print(
                f"{result['scenario_file']:28}"
                f"{result['conditioned_event_count']:>8}"
                f"{result['removed_event_count']:>9}"
                f"{result['prediction']:>24}"
                f"{result['ground_truth']:>24}"
                f"{str(result['correct']):>9}"
            )

        print()
        print(
            f"Verification accuracy: "
            f"{condition['verification_accuracy']:.3f} "
            f"({condition['correct_predictions']}/"
            f"{condition['scenario_count']})"
        )


def main() -> None:
    experiment_results = load_results()

    condition_results = []

    for condition_name in EVIDENCE_CONDITION_ORDER:
        condition_results.append(
            evaluate_condition(
                experiment_results,
                condition_name=condition_name,
            )
        )

    output = {
        "experiment": "experiment-001",
        "evaluation": "conditioned_verification",
        "ground_truth_usage": (
            "comparison_only_after_prediction"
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