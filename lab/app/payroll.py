import json
from pathlib import Path
from typing import Dict

from .authorization import AuthorizationService
from .models import AccessRequest, PayrollRecord, PayrollResponse


class PayrollRepository:
    def __init__(self, data_path: Path):
        self.data_path = data_path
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

    def get(self, resource_id: str) -> PayrollRecord | None:
        return self.records.get(resource_id)


class PayrollService:
    def __init__(
        self,
        repository: PayrollRepository,
        authorization_service: AuthorizationService,
    ):
        self.repository = repository
        self.authorization_service = authorization_service

    def read_payroll(self, request: AccessRequest) -> PayrollResponse:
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
            return PayrollResponse(
                success=False,
                status_code=403,
                resource_id=resource.resource_id,
                authorization_decision=authorization.decision,
                error="Access denied by authorization policy.",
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
