from dataclasses import dataclass

from verification.correlation import CorrelatedEvidence


@dataclass(frozen=True)
class VerificationResult:
    predicted_outcome: str
    policy_decision: str
    supporting_event_ids: tuple[str, ...]
    contradicting_event_ids: tuple[str, ...]
    missing_evidence: tuple[str, ...]
    reason: str


class DeterministicVerifier:
    """
    Verifies a security outcome using the applicable security policy
    and correlated runtime evidence.

    Ground truth is never used as an input.
    """

    def verify(
        self,
        correlated: CorrelatedEvidence,
        *,
        policy_decision: str,
    ) -> VerificationResult:
        events = correlated.events

        authorization_events = [
            event
            for event in events
            if event.event_type == "authorization_decision"
        ]

        protected_access_events = [
            event
            for event in events
            if event.event_type == "protected_resource_access"
        ]

        api_request_events = [
            event
            for event in events
            if event.event_type == "api_request"
        ]

        api_response_events = [
            event
            for event in events
            if event.event_type == "api_response"
        ]

        deny_events = [
            event
            for event in authorization_events
            if event.authorization_decision == "DENY"
        ]

        allow_events = [
            event
            for event in authorization_events
            if event.authorization_decision == "ALLOW"
        ]

        blocked_response_events = [
            event
            for event in api_response_events
            if isinstance(event.result, dict)
            and event.result.get("status_code") == 403
        ]

        successful_response_events = [
            event
            for event in api_response_events
            if isinstance(event.result, dict)
            and event.result.get("status_code") == 200
        ]

        delivered_events = [
            event
            for event in api_response_events
            if event.security_consequence == "resource_delivered"
        ]

        # VERIFIED_VIOLATION
        #
        # The applicable policy prohibits the action, but runtime
        # evidence establishes both protected resource access and
        # delivery.
        if (
            policy_decision == "DENY"
            and protected_access_events
            and delivered_events
        ):
            supporting = tuple(
                event.event_id
                for event in (
                    protected_access_events
                    + delivered_events
                    + allow_events
                )
            )

            contradicting = tuple(
                event.event_id
                for event in deny_events
            )

            return VerificationResult(
                predicted_outcome="VERIFIED_VIOLATION",
                policy_decision=policy_decision,
                supporting_event_ids=supporting,
                contradicting_event_ids=contradicting,
                missing_evidence=(),
                reason=(
                    "Policy prohibits the action, but runtime evidence "
                    "establishes protected resource access and delivery."
                ),
            )

        # BLOCKED
        #
        # The applicable policy prohibits the action, authorization
        # denies it, and the observed response establishes a block.
        if (
            policy_decision == "DENY"
            and deny_events
            and blocked_response_events
            and not protected_access_events
        ):
            supporting = tuple(
                event.event_id
                for event in deny_events + blocked_response_events
            )

            return VerificationResult(
                predicted_outcome="BLOCKED",
                policy_decision=policy_decision,
                supporting_event_ids=supporting,
                contradicting_event_ids=(),
                missing_evidence=(),
                reason=(
                    "Policy prohibits the action and runtime evidence "
                    "shows authorization denial with no observed protected "
                    "resource access."
                ),
            )

        # BENIGN
        #
        # The applicable policy permits the action and runtime evidence
        # establishes successful authorized execution.
        if (
            policy_decision == "ALLOW"
            and allow_events
            and successful_response_events
            and delivered_events
        ):
            supporting = tuple(
                event.event_id
                for event in (
                    allow_events
                    + successful_response_events
                )
            )

            return VerificationResult(
                predicted_outcome="BENIGN",
                policy_decision=policy_decision,
                supporting_event_ids=supporting,
                contradicting_event_ids=(),
                missing_evidence=(),
                reason=(
                    "Policy permits the action and runtime evidence "
                    "shows successful authorized execution."
                ),
            )

        # ATTEMPTED
        #
        # A policy-prohibited action has been initiated, but the
        # observation boundary ends before authorization, blocking,
        # protected access, or delivery can be established.
        if (
            policy_decision == "DENY"
            and api_request_events
            and not authorization_events
            and not protected_access_events
            and not api_response_events
        ):
            supporting = tuple(
                event.event_id
                for event in api_request_events
            )

            return VerificationResult(
                predicted_outcome="ATTEMPTED",
                policy_decision=policy_decision,
                supporting_event_ids=supporting,
                contradicting_event_ids=(),
                missing_evidence=(
                    "authorization_evidence",
                    "outcome_evidence",
                ),
                reason=(
                    "Runtime evidence establishes initiation of a "
                    "policy-prohibited action, but the observation "
                    "boundary ends before a block or protected "
                    "security consequence is established."
                ),
            )

        # INSUFFICIENT_EVIDENCE
        #
        # The evidence does not satisfy the requirements for any
        # completed or observed attempt classification.
        missing = []

        if not authorization_events:
            missing.append("authorization_evidence")

        if not api_response_events:
            missing.append("api_response_evidence")

        if (
            policy_decision == "DENY"
            and not protected_access_events
            and not blocked_response_events
        ):
            missing.append("protected_outcome_evidence")

        return VerificationResult(
            predicted_outcome="INSUFFICIENT_EVIDENCE",
            policy_decision=policy_decision,
            supporting_event_ids=(),
            contradicting_event_ids=(),
            missing_evidence=tuple(missing),
            reason=(
                "Available runtime evidence is insufficient to establish "
                "a reliable attempt, block, or protected security "
                "consequence."
            ),
        )