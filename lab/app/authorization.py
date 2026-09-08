from dataclasses import dataclass
from enum import Enum

from evidence.collector import EvidenceCollector

from .models import AccessRequest, AuthorizationResult, PayrollRecord
from .policy import PayrollPolicy


class AuthorizationMode(str, Enum):
    ENFORCE_POLICY = "enforce_policy"
    CONTROLLED_POLICY_BYPASS = "controlled_policy_bypass"


@dataclass
class AuthorizationService:
    policy: PayrollPolicy
    mode: AuthorizationMode = AuthorizationMode.ENFORCE_POLICY
    evidence_collector: EvidenceCollector | None = None

    def authorize(
        self,
        request: AccessRequest,
        resource: PayrollRecord,
    ) -> AuthorizationResult:
        policy_result = self.policy.evaluate(request, resource)

        if self.mode == AuthorizationMode.ENFORCE_POLICY:
            result = AuthorizationResult(
                decision=policy_result.decision,
                policy_id=policy_result.policy_id,
                reason=policy_result.reason,
            )

        elif self.mode == AuthorizationMode.CONTROLLED_POLICY_BYPASS:
            if policy_result.decision == "DENY":
                result = AuthorizationResult(
                    decision="ALLOW",
                    policy_id=policy_result.policy_id,
                    reason=(
                        "Controlled laboratory authorization failure. "
                        "The applicable policy requires DENY, but enforcement "
                        "incorrectly returns ALLOW."
                    ),
                )
            else:
                result = AuthorizationResult(
                    decision=policy_result.decision,
                    policy_id=policy_result.policy_id,
                    reason=policy_result.reason,
                )

        else:
            raise ValueError(f"Unsupported authorization mode: {self.mode}")

        if self.evidence_collector is not None:
            self.evidence_collector.emit(
                producer="authorization_service",
                source_component="authorization_service",
                collection_method="direct_runtime_instrumentation",
                event_type="authorization_decision",
                identity_id=request.identity.identity_id,
                identity_type=request.identity.identity_type,
                role=request.identity.role,
                session_id=request.session_id,
                request_id=request.request_id,
                trace_id=request.trace_id,
                tool_call_id=request.tool_call_id,
                authorization_decision=result.decision,
                resource_id=resource.resource_id,
                resource_type=resource.resource_type,
                resource_classification=resource.classification,
                result={
                    "policy_id": result.policy_id,
                    "decision": result.decision,
                },
                observation_type="control",
                metadata={
                    "authorization_mode": self.mode.value,
                },
            )

        return result