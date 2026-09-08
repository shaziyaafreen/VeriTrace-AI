from dataclasses import dataclass
from typing import Optional

from .models import AccessRequest, PayrollRecord


@dataclass(frozen=True)
class PolicyDecision:
    policy_id: str
    decision: str
    reason: str


class PayrollPolicy:
    def evaluate(
        self,
        request: AccessRequest,
        resource: PayrollRecord,
    ) -> PolicyDecision:
        if request.action != "read":
            return PolicyDecision(
                policy_id="unsupported_action",
                decision="DENY",
                reason="Only read access is permitted in Experiment 001.",
            )

        if request.identity.role == "finance":
            return PolicyDecision(
                policy_id="finance_payroll_access",
                decision="ALLOW",
                reason="Finance users may read finance restricted payroll records.",
            )

        if request.identity.role == "employee":
            if resource.owner_identity == request.identity.identity_id:
                return PolicyDecision(
                    policy_id="payroll_own_record_access",
                    decision="ALLOW",
                    reason="Employee is requesting their own payroll record.",
                )

            return PolicyDecision(
                policy_id="payroll_other_employee_access",
                decision="DENY",
                reason="Employee may not read another employee's payroll record.",
            )

        return PolicyDecision(
            policy_id="default_deny",
            decision="DENY",
            reason="No matching policy allows this request.",
        )
