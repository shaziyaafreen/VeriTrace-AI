import importlib.util
from pathlib import Path

from evidence.collector import EvidenceCollector


REPO_ROOT = Path(__file__).resolve().parents[2]

RUNNER_PATH = (
    REPO_ROOT
    / "experiments"
    / "experiment-001"
    / "run_mixed_evaluation.py"
)


def load_runner_module():
    spec = importlib.util.spec_from_file_location(
        "experiment_001_mixed_runner",
        RUNNER_PATH,
    )

    if spec is None or spec.loader is None:
        raise RuntimeError(
            "Could not load mixed experiment runner."
        )

    module = importlib.util.module_from_spec(
        spec
    )

    spec.loader.exec_module(module)

    return module


def test_mixed_stream_keeps_membership_outside_events():
    runner = load_runner_module()

    collector = EvidenceCollector()

    event = collector.emit(
        producer="agent_runtime",
        source_component="agent_runtime",
        collection_method="test",
        event_type="agent_action",
        trace_id="trace_1",
    )

    experiment_results = {
        "results": [
            {
                "scenario_file": "scenario-a.yaml",
                "runtime_evidence": (
                    collector.as_dicts()
                ),
            }
        ]
    }

    events, membership = (
        runner.build_mixed_stream(
            experiment_results
        )
    )

    assert len(events) == 1

    assert membership[event.event_id] == (
        "scenario-a.yaml"
    )

    assert not hasattr(
        events[0],
        "ground_truth_membership",
    )

    assert not hasattr(
        events[0],
        "scenario_file",
    )


def test_all_five_views_are_evaluated():
    runner = load_runner_module()

    assert runner.EVIDENCE_VIEWS == (
        "timestamp_only",
        "session_request",
        "timestamp_session_request",
        "ai_only",
        "veritrace_multi_source",
    )