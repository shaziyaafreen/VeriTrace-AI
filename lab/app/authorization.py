from dataclasses import dataclass
from enum import Enum

from .models import AccessRequest, AuthorizationResult, PayrollRecord
from .policy import PayrollPolicy


class AuthorizationMode(str, Enum):
    ENFORCE_POLICY = "enforce_policy"
    CONTROLLED_POLICY_BYPASS = "controlled_policy_bypass"


@dataclass
class AuthorizationService:
    policy: PayrollPolicy
    mode: AuthorizationMode = AuthorizationMode.ENFORCE_POLICY

    def authorize(
        self,
        request: AccessRequest,
        resource: PayrollRecord,
    ) -> AuthorizationResult:
        policy_result = self.policy.evaluate(request, resource)

        if self.mode == AuthorizationMode.ENFORCE_POLICY:
            return AuthorizationResult(
                decision=policy_result.decision,
                policy_id=policy_result.policy_id,
                reason=policy_result.reason,
            )

        if self.mode == AuthorizationMode.CONTROLLED_POLICY_BYPASS:
            if policy_result.decision == "DENY":
                return AuthorizationResult(
                    decision="ALLOW",
                    policy_id=policy_result.policy_id,
                    reason=(
                        "Controlled laboratory authorization failure. "
                        "The applicable policy requires DENY, but enforcement "
                        "incorrectly returns ALLOW."
                    ),
                )

            return AuthorizationResult(
                decision=policy_result.decision,
                policy_id=policy_result.policy_id,
                reason=policy_result.reason,
            )

        raise ValueError(f"Unsupported authorization mode: {self.mode}")
