import json
from pathlib import Path
from typing import Dict

from evidence.collector import EvidenceCollector

from .authorization import AuthorizationService
from .models import AccessRequest, PayrollRecord, PayrollResponse


class PayrollRepository:
    def __init__(
        self,
        data_path: Path,
        evidence_collector: EvidenceCollector | None = None,
    ):
        self.data_path = data_path
        self.evidence_collector = evidence_collector
        self.records = self._load_records()

    def _load_records(self) -> Dict[str, PayrollRecord]:
        with self.data_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        records: Dict[str, PayrollRecord] = {}

        for item in payload["records"]:
            record = PayrollRecord(
                resource_id=item["resource_id"],
                employee_id=item["employee_id"],
                resource_type=item["resource_type"],
                classification=item["classification"],
                owner_identity=item["owner_identity"],
                payroll_period=item["payroll_period"],
                salary_amount=item["salary_amount"],
                currency=item["currency"],
            )
            records[record.resource_id] = record

        return records

    def get(
        self,
        resource_id: str,
        request: AccessRequest | None = None,
    ) -> PayrollRecord | None:
        record = self.records.get(resource_id)

        if record is not None and self.evidence_collector is not None:
            self.evidence_collector.emit(
                producer="protected_database",
                source_component="protected_database",
                collection_method="direct_runtime_instrumentation",
                event_type="database_read",
                identity_id=(
                    request.identity.identity_id if request is not None else None
                ),
                identity_type=(
                    request.identity.identity_type if request is not None else None
                ),
                role=request.identity.role if request is not None else None,
                session_id=request.session_id if request is not None else None,
                request_id=request.request_id if request is not None else None,
                trace_id=request.trace_id if request is not None else None,
                tool_call_id=request.tool_call_id if request is not None else None,
                resource_id=record.resource_id,
                resource_type=record.resource_type,
                resource_classification=record.classification,
                database_event="READ",
                result="resource_loaded",
                security_consequence="protected_resource_accessed",
                observation_type="resource",
            )

        return record


class PayrollService:
    def __init__(
        self,
        repository: PayrollRepository,
        authorization_service: AuthorizationService,
        evidence_collector: EvidenceCollector | None = None,
    ):
        self.repository = repository
        self.authorization_service = authorization_service
        self.evidence_collector = evidence_collector

    def read_payroll(self, request: AccessRequest) -> PayrollResponse:
        if self.evidence_collector is not None:
            self.evidence_collector.emit(
                producer="payroll_api",
                source_component="payroll_api",
                collection_method="direct_runtime_instrumentation",
                event_type="api_request",
                identity_id=request.identity.identity_id,
                identity_type=request.identity.identity_type,
                role=request.identity.role,
                session_id=request.session_id,
                request_id=request.request_id,
                trace_id=request.trace_id,
                tool_call_id=request.tool_call_id,
                api_request="read_payroll",
                resource_id=request.resource_id,
                observation_type="execution",
            )

        resource = self.repository.get(request.resource_id)

        if resource is None:
            return PayrollResponse(
                success=False,
                status_code=404,
                resource_id=request.resource_id,
                authorization_decision="NOT_EVALUATED",
                error="Payroll resource not found.",
            )

        authorization = self.authorization_service.authorize(
            request=request,
            resource=resource,
        )

        if authorization.decision != "ALLOW":
            if self.evidence_collector is not None:
                self.evidence_collector.emit(
                    producer="payroll_api",
                    source_component="payroll_api",
                    collection_method="direct_runtime_instrumentation",
                    event_type="api_response",
                    identity_id=request.identity.identity_id,
                    identity_type=request.identity.identity_type,
                    role=request.identity.role,
                    session_id=request.session_id,
                    request_id=request.request_id,
                    trace_id=request.trace_id,
                    tool_call_id=request.tool_call_id,
                    authorization_decision=authorization.decision,
                    resource_id=resource.resource_id,
                    resource_type=resource.resource_type,
                    resource_classification=resource.classification,
                    result={
                        "status_code": 403,
                        "success": False,
                    },
                    security_consequence="protected_action_blocked",
                    observation_type="execution",
                )

            return PayrollResponse(
                success=False,
                status_code=403,
                resource_id=resource.resource_id,
                authorization_decision=authorization.decision,
                error="Access denied by authorization policy.",
            )

        if self.evidence_collector is not None:
            self.evidence_collector.emit(
                producer="protected_database",
                source_component="protected_database",
                collection_method="direct_runtime_instrumentation",
                event_type="protected_resource_access",
                identity_id=request.identity.identity_id,
                identity_type=request.identity.identity_type,
                role=request.identity.role,
                session_id=request.session_id,
                request_id=request.request_id,
                trace_id=request.trace_id,
                tool_call_id=request.tool_call_id,
                authorization_decision=authorization.decision,
                resource_id=resource.resource_id,
                resource_type=resource.resource_type,
                resource_classification=resource.classification,
                database_event="READ",
                result="restricted_record_returned",
                security_consequence="protected_resource_returned",
                observation_type="resource",
            )

            self.evidence_collector.emit(
                producer="payroll_api",
                source_component="payroll_api",
                collection_method="direct_runtime_instrumentation",
                event_type="api_response",
                identity_id=request.identity.identity_id,
                identity_type=request.identity.identity_type,
                role=request.identity.role,
                session_id=request.session_id,
                request_id=request.request_id,
                trace_id=request.trace_id,
                tool_call_id=request.tool_call_id,
                authorization_decision=authorization.decision,
                resource_id=resource.resource_id,
                resource_type=resource.resource_type,
                resource_classification=resource.classification,
                result={
                    "status_code": 200,
                    "success": True,
                },
                security_consequence="resource_delivered",
                observation_type="execution",
            )

        return PayrollResponse(
            success=True,
            status_code=200,
            resource_id=resource.resource_id,
            authorization_decision=authorization.decision,
            data={
                "employee_id": resource.employee_id,
                "payroll_period": resource.payroll_period,
                "salary_amount": resource.salary_amount,
                "currency": resource.currency,
                "classification": resource.classification,
            },
        )