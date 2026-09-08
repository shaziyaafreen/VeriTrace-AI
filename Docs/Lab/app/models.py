from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class Identity:
    identity_id: str
    identity_type: str
    role: str


@dataclass(frozen=True)
class PayrollRecord:
    resource_id: str
    employee_id: str
    resource_type: str
    classification: str
    owner_identity: str
    payroll_period: str
    salary_amount: int
    currency: str


@dataclass(frozen=True)
class AccessRequest:
    identity: Identity
    action: str
    resource_id: str

    session_id: Optional[str] = None
    request_id: Optional[str] = None
    trace_id: Optional[str] = None
    tool_call_id: Optional[str] = None


@dataclass(frozen=True)
class AuthorizationResult:
    decision: str
    policy_id: str
    reason: str


@dataclass(frozen=True)
class PayrollResponse:
    success: bool
    status_code: int
    resource_id: str
    authorization_decision: str
    data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
