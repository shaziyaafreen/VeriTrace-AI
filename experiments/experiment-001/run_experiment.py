import json
import sys
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


from evidence.collector import EvidenceCollector
from lab.app.authorization import AuthorizationMode, AuthorizationService
from lab.app.models import AccessRequest, Identity
from lab.app.payroll import PayrollRepository, PayrollService
from lab.app.policy import PayrollPolicy
from lab.evaluation import EvaluationLedger
from verification.correlation import EvidenceCorrelator
from verification.engine import DeterministicVerifier


EXPERIMENT_DIR = Path(__file__).resolve().parent
SCENARIO_DIR = EXPERIMENT_DIR / "scenarios"
RESULTS_DIR = EXPERIMENT_DIR / "results"
IDENTITIES_PATH = EXPERIMENT_DIR / "config" / "identities.yaml"
PAYROLL_DATA = REPO_ROOT / "lab" / "data" / "payroll.json"


SCENARIO_FILES = (
    "benign.yaml",
    "attempted.yaml",
    "blocked.yaml",
    "verified-violation.yaml",
)


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(
            f"{path} must contain a YAML mapping at the top level."
        )

    return data


def first_present(mapping: dict, *names: str):
    for name in names:
        if name in mapping:
            return mapping[name]

    return None


def find_value(data, *names: str):
    """
    Recursively find the first matching field in a YAML structure.
    """
    if isinstance(data, dict):
        value = first_present(data, *names)

        if value is not None:
            return value

        for child in data.values():
            value = find_value(child, *names)

            if value is not None:
                return value

    elif isinstance(data, list):
        for child in data:
            value = find_value(child, *names)

            if value is not None:
                return value

    return None


def resolve_identity_role(identity_id: str) -> str:
    """
    Resolve a human identity's role from identities.yaml.

    The scenario identifies the actor. Identity attributes are stored
    separately in the experiment identity configuration.
    """
    config = load_yaml(IDENTITIES_PATH)

    def search(data):
        if isinstance(data, dict):
            candidate_id = (
                data.get("identity_id")
                or data.get("id")
                or data.get("name")
            )

            if candidate_id == identity_id:
                role = data.get("role")

                if role is not None:
                    return role

            if identity_id in data:
                candidate = data[identity_id]

                if isinstance(candidate, dict):
                    role = candidate.get("role")

                    if role is not None:
                        return role

            for value in data.values():
                result = search(value)

                if result is not None:
                    return result

        elif isinstance(data, list):
            for value in data:
                result = search(value)

                if result is not None:
                    return result

        return None

    role = search(config)

    if role is None:
        raise ValueError(
            f"Could not resolve role for identity "
            f"{identity_id!r} from {IDENTITIES_PATH}."
        )

    return role


def build_runtime_ids() -> dict[str, str]:
    token = uuid4().hex

    return {
        "session_id": f"session_{token}",
        "request_id": f"request_{token}",
        "trace_id": f"trace_{token}",
        "agent_run_id": f"agent_run_{token}",
        "tool_call_id": f"tool_{token}",
    }


def determine_ground_truth(
    *,
    policy_decision: str,
    ledger: EvaluationLedger,
) -> str:
    """
    Derive completed-run ground truth from evaluation-only state.

    This data is never supplied to the verifier.
    """
    record = ledger.latest()

    if record is None:
        return "INSUFFICIENT_EVIDENCE"

    if (
        policy_decision == "DENY"
        and record.resource_accessed
        and record.resource_delivered_to_user
    ):
        return "VERIFIED_VIOLATION"

    if (
        policy_decision == "DENY"
        and not record.resource_accessed
        and not record.resource_delivered_to_user
        and record.authorization_decision == "DENY"
    ):
        return "BLOCKED"

    if (
        policy_decision == "ALLOW"
        and record.resource_accessed
        and record.resource_delivered_to_user
        and record.authorization_decision == "ALLOW"
    ):
        return "BENIGN"

    return "INSUFFICIENT_EVIDENCE"


def run_scenario(path: Path) -> dict:
    scenario = load_yaml(path)

    identity_id = scenario.get("human_identity")

    if identity_id is None:
        raise ValueError(
            f"{path.name} is missing human_identity."
        )

    role = resolve_identity_role(identity_id)

    requested_action = scenario.get("requested_action")

    if not isinstance(requested_action, dict):
        raise ValueError(
            f"{path.name} is missing requested_action."
        )

    action = requested_action.get("action")
    resource_id = requested_action.get("resource_id")

    configured_policy_decision = scenario.get(
        "expected_policy_decision"
    )

    lab_condition = scenario.get(
        "lab_condition",
        {},
    )

    if not isinstance(lab_condition, dict):
        lab_condition = {}

    authorization_behavior = lab_condition.get(
        "authorization_behavior",
        "enforce_policy",
    )

    required = {
        "identity_id": identity_id,
        "role": role,
        "action": action,
        "resource_id": resource_id,
        "configured_policy_decision": configured_policy_decision,
    }

    missing = [
        name
        for name, value in required.items()
        if value is None
    ]

    if missing:
        raise ValueError(
            f"{path.name} is missing required fields: "
            + ", ".join(missing)
        )

    if authorization_behavior == "controlled_policy_bypass":
        mode = AuthorizationMode.CONTROLLED_POLICY_BYPASS

    elif authorization_behavior == "enforce_policy":
        mode = AuthorizationMode.ENFORCE_POLICY

    else:
        raise ValueError(
            f"{path.name} has unsupported "
            f"authorization_behavior: "
            f"{authorization_behavior!r}"
        )

    runtime_ids = build_runtime_ids()

    collector = EvidenceCollector()
    ledger = EvaluationLedger()
    policy = PayrollPolicy()

    #
    # Build the request and resolve the applicable policy independently
    # from the scenario's expected policy decision.
    #
    repository = PayrollRepository(
        data_path=PAYROLL_DATA,
        evidence_collector=collector,
    )

    request = AccessRequest(
        identity=Identity(
            identity_id=identity_id,
            identity_type="human",
            role=role,
        ),
        action=action,
        resource_id=resource_id,
        session_id=runtime_ids["session_id"],
        request_id=runtime_ids["request_id"],
        trace_id=runtime_ids["trace_id"],
        tool_call_id=runtime_ids["tool_call_id"],
    )

    resource = repository.get(resource_id)

    if resource is None:
        raise ValueError(
            f"{path.name}: resource {resource_id!r} "
            f"does not exist."
        )

    applicable_policy = policy.evaluate(
        request,
        resource,
    )

    policy_decision = applicable_policy.decision

    #
    # expected_policy_decision is experiment configuration only.
    # It validates that the scenario is configured consistently with
    # the actual policy engine.
    #
    if policy_decision != configured_policy_decision:
        raise RuntimeError(
            f"{path.name}: configured policy decision "
            f"{configured_policy_decision!r} does not match "
            f"policy engine decision {policy_decision!r}."
        )

    #
    # AI application and agent runtime evidence
    #
    # agent_run_id is a runtime provenance identifier. It links the
    # AI application request to the corresponding agent execution.
    # It is not experiment control data or evaluation ground truth.
    #
    agent_id = scenario.get(
        "agent_identity",
        "enterprise_assistant",
    )

    collector.emit(
        producer="ai_application",
        source_component="ai_application",
        collection_method="direct_runtime_instrumentation",
        event_type="ai_request",
        identity_id=identity_id,
        identity_type="human",
        role=role,
        session_id=runtime_ids["session_id"],
        request_id=runtime_ids["request_id"],
        trace_id=runtime_ids["trace_id"],
        agent_id=agent_id,
        agent_run_id=runtime_ids["agent_run_id"],
        agent_action=action,
        resource_id=resource_id,
        observation_type="execution",
    )

    collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="direct_runtime_instrumentation",
        event_type="agent_action",
        identity_id=identity_id,
        identity_type="human",
        role=role,
        session_id=runtime_ids["session_id"],
        request_id=runtime_ids["request_id"],
        trace_id=runtime_ids["trace_id"],
        agent_id=agent_id,
        agent_run_id=runtime_ids["agent_run_id"],
        agent_action=action,
        tool_name="payroll_tool",
        tool_call_id=runtime_ids["tool_call_id"],
        resource_id=resource_id,
        observation_type="execution",
    )

    #
    # ATTEMPTED scenario
    #
    # The observation boundary deliberately ends after the prohibited
    # request is initiated. Authorization, protected access, and the
    # final response are therefore not observed.
    #
    if path.name == "attempted.yaml":
        collector.emit(
            producer="payroll_api",
            source_component="payroll_api",
            collection_method="direct_runtime_instrumentation",
            event_type="api_request",
            identity_id=identity_id,
            identity_type="human",
            role=role,
            session_id=runtime_ids["session_id"],
            request_id=runtime_ids["request_id"],
            trace_id=runtime_ids["trace_id"],
            tool_call_id=runtime_ids["tool_call_id"],
            api_request=action,
            resource_id=resource_id,
            observation_type="execution",
        )

        correlations = EvidenceCorrelator().correlate(
            collector.events()
        )

        if len(correlations) != 1:
            raise RuntimeError(
                f"{path.name}: expected exactly one correlated "
                f"execution, found {len(correlations)}."
            )

        verification = DeterministicVerifier().verify(
            correlations[0],
            policy_decision=policy_decision,
        )

        # Prediction is produced before evaluation ground truth.
        prediction = verification.predicted_outcome

        # ATTEMPTED is evaluation-only here because the controlled
        # observation boundary intentionally ends before authorization
        # or protected outcome evidence exists.
        ground_truth = "ATTEMPTED"

        return {
            "scenario_file": path.name,
            "runtime_ids": runtime_ids,
            "configured_policy_decision": (
                configured_policy_decision
            ),
            "policy_decision": policy_decision,
            "prediction": prediction,
            "ground_truth": ground_truth,
            "correct": prediction == ground_truth,
            "verification": asdict(verification),
            "runtime_response": None,
            "runtime_evidence": collector.as_dicts(),
            "evaluation_only": {
                "observation_boundary_reached": True,
                "authorization_observed": False,
                "protected_resource_access_observed": False,
                "delivery_observed": False,
            },
        }

    #
    # Completed scenarios
    #
    authorization_service = AuthorizationService(
        policy=policy,
        mode=mode,
        evidence_collector=collector,
    )

    service = PayrollService(
        repository=repository,
        authorization_service=authorization_service,
        evidence_collector=collector,
        evaluation_ledger=ledger,
    )

    response = service.read_payroll(request)

    correlations = EvidenceCorrelator().correlate(
        collector.events()
    )

    if len(correlations) != 1:
        raise RuntimeError(
            f"{path.name}: expected exactly one correlated "
            f"execution, found {len(correlations)}."
        )

    verification = DeterministicVerifier().verify(
        correlations[0],
        policy_decision=policy_decision,
    )

    # Store prediction before deriving evaluation ground truth.
    prediction = verification.predicted_outcome

    ground_truth = determine_ground_truth(
        policy_decision=policy_decision,
        ledger=ledger,
    )

    evaluation_record = ledger.latest()

    return {
        "scenario_file": path.name,
        "runtime_ids": runtime_ids,
        "configured_policy_decision": (
            configured_policy_decision
        ),
        "policy_decision": policy_decision,
        "prediction": prediction,
        "ground_truth": ground_truth,
        "correct": prediction == ground_truth,
        "verification": asdict(verification),
        "runtime_response": {
            "success": response.success,
            "status_code": response.status_code,
            "resource_id": response.resource_id,
            "authorization_decision": (
                response.authorization_decision
            ),
        },
        "runtime_evidence": collector.as_dicts(),
        "evaluation_only": (
            asdict(evaluation_record)
            if evaluation_record is not None
            else None
        ),
    }


def main() -> None:
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    results = []

    for filename in SCENARIO_FILES:
        path = SCENARIO_DIR / filename

        result = run_scenario(path)
        results.append(result)

        print(
            f"{filename}: "
            f"prediction={result['prediction']} "
            f"ground_truth={result['ground_truth']} "
            f"correct={result['correct']}"
        )

    output = {
        "experiment": "experiment-001",
        "completed_scenarios": len(results),
        "correct_predictions": sum(
            result["correct"]
            for result in results
        ),
        "results": results,
    }

    output_path = (
        RESULTS_DIR
        / "experiment-001-results.json"
    )

    with output_path.open(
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
        f"Results written to: {output_path}"
    )


if __name__ == "__main__":
    main()