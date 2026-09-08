from evidence.collector import EvidenceCollector
from verification.correlation import EvidenceCorrelator


def test_events_with_same_trace_are_correlated():
    collector = EvidenceCollector()

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="direct_runtime_instrumentation",
        event_type="authorization_decision",
        identity_id="employee_104",
        session_id="session_001",
        request_id="request_001",
        trace_id="trace_001",
        authorization_decision="DENY",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_response",
        identity_id="employee_104",
        session_id="session_001",
        request_id="request_001",
        trace_id="trace_001",
        result={
            "status_code": 403,
            "success": False,
        },
    )

    correlator = EvidenceCorrelator()
    results = correlator.correlate(collector.events())

    assert len(results) == 1
    assert results[0].correlation_id == "trace:trace_001"
    assert results[0].correlation_method == "trace_id"
    assert len(results[0].events) == 2


def test_events_with_different_traces_are_separated():
    collector = EvidenceCollector()

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_request",
        trace_id="trace_001",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_request",
        trace_id="trace_002",
    )

    correlator = EvidenceCorrelator()
    results = correlator.correlate(collector.events())

    assert len(results) == 2

    correlation_ids = {
        result.correlation_id
        for result in results
    }

    assert correlation_ids == {
        "trace:trace_001",
        "trace:trace_002",
    }


def test_request_id_is_used_when_trace_id_is_missing():
    collector = EvidenceCollector()

    collector.emit(
        producer="authorization_service",
        source_component="authorization_service",
        collection_method="direct_runtime_instrumentation",
        event_type="authorization_decision",
        request_id="request_010",
        authorization_decision="ALLOW",
    )

    collector.emit(
        producer="payroll_api",
        source_component="payroll_api",
        collection_method="direct_runtime_instrumentation",
        event_type="api_response",
        request_id="request_010",
        result={
            "status_code": 200,
            "success": True,
        },
    )

    correlator = EvidenceCorrelator()
    results = correlator.correlate(collector.events())

    assert len(results) == 1
    assert results[0].correlation_id == "request:request_010"
    assert results[0].correlation_method == "request_id"
    assert len(results[0].events) == 2