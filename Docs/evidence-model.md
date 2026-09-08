# VeriTrace AI Evidence Model

## Overview

VeriTrace AI investigates whether evidence from different parts of an AI
enabled application can be combined to determine what actually happened
during a security relevant interaction.

The evidence model defines:

1.  what information VeriTrace collects
2.  where that information comes from
3.  how separate observations are connected
4.  which observations support a security conclusion
5.  how uncertainty and missing evidence are represented

The model is designed for controlled experiments involving LLM, RAG, and
agentic applications.

Its purpose is not simply to collect logs.

The purpose is to create a structured representation that can support
verification and attack path reconstruction.

## Core Principle

VeriTrace separates three concepts:

``` text
Observed Evidence
        ↓
Evidence Relationships
        ↓
Security Conclusion
```

Observed evidence represents information directly recorded by the
experimental environment.

Evidence relationships describe how those observations are connected.

The security conclusion is produced after the available runtime evidence
has been evaluated against the applicable security policy. Experimental
ground truth remains separate and is used only afterward to evaluate
whether the conclusion was correct.

This separation is important because an AI generated explanation should
not be treated as proof of what occurred.

For example:

``` text
Agent Output:
"I accessed the payroll database."
```

does not prove that the database was accessed.

A stronger conclusion could require evidence such as:

``` text
Tool Invocation
        ↓
API Request
        ↓
Authorization Decision
        ↓
Database Read
        ↓
Protected Resource Returned
```

## 1. Evidence Model Goals

The initial model should support five research needs.

### Verification

Determine whether a security relevant action resulted in measurable
security impact.

### Differentiation

Distinguish between benign behavior, attempted attacks, blocked attacks,
successful violations, and potentially cases where the available
evidence is insufficient.

### Correlation

Connect observations produced by different components of the
application.

### Attack Path Reconstruction

Represent relationships between events instead of relying only on
timestamp order.

### Reproducibility

Preserve deterministic evidence so that experimental conclusions can be
inspected and reproduced.

# 2. Evidence Layers

VeriTrace collects evidence from several logical layers.

``` mermaid
flowchart TD

    A[User and Identity Layer]
    B[AI Application Layer]
    C[Agent and Tool Layer]
    D[Authorization Layer]
    E[API and Application Layer]
    F[Retrieval Layer]
    G[Data and Resource Layer]
    H[Security Telemetry Layer]

    A --> I[Evidence Store]
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I

    I --> J[Correlation]
    J --> K[Verification]
    K --> L[Evidence Supported Path]
```

Each layer answers a different question.

## User and Identity Layer

Answers:

``` text
Who initiated the interaction?

Which identity was authenticated?

Which role or permission context was active?
```

Possible evidence includes:

``` text
User ID
Identity ID
Role
Authentication Event
Session ID
```

## AI Application Layer

Answers:

``` text
What input reached the AI application?

What did the model or agent decide to do?

Was suspicious AI behavior observed?
```

Possible evidence includes:

``` text
Prompt Reference
Model Request
Model Response
Agent Decision
Reasoning Metadata
Application Event
```

Raw chain of thought is not required or assumed to be available.

The model should rely on observable application actions and recorded
execution metadata.

## Agent and Tool Layer

Answers:

``` text
Which tool did the agent attempt to use?

What arguments were supplied?

Did the tool execute?

What result was returned?
```

Possible evidence includes:

``` text
Tool Name
Tool Call ID
Tool Arguments Reference
Execution Status
Tool Result
Agent ID
```

## Authorization Layer

Answers:

``` text
Was the requested action permitted?

Which policy or rule produced that decision?

Which identity and resource were evaluated?
```

Possible evidence includes:

``` text
Authorization Decision
Subject
Action
Resource
Policy Reference
Decision Reason
```

The authorization decision is particularly important when distinguishing
an attempted attack from an actual violation.

## API and Application Layer

Answers:

``` text
Which request reached the backend?

Which endpoint was called?

Was the action executed successfully?
```

Possible evidence includes:

``` text
Request ID
Trace ID
Endpoint
HTTP Method
Response Status
Application Result
Service Identity
```

## Retrieval Layer

Answers:

``` text
Which documents or chunks were retrieved?

Was the requested information permitted for the current identity?

Did retrieved content influence later actions?
```

Possible evidence includes:

``` text
Retrieval Query
Retrieved Document IDs
Chunk IDs
Vector Search Event
Collection
Access Classification
Retrieval Result
```

## Data and Resource Layer

Answers:

``` text
Was a protected resource actually accessed?

Which record or resource was involved?

Was information returned or modified?
```

Possible evidence includes:

``` text
Database Query
Resource ID
Resource Classification
Database Result
Rows Returned
File Access
Record Access
Modification Event
```

## Security Telemetry Layer

Answers:

``` text
What independent security observations support the event?

Were controls triggered?

Were related events observed outside the AI component?
```

Possible evidence includes:

``` text
Authentication Logs
Authorization Logs
API Logs
Database Audit Logs
Application Logs
Security Alerts
Trace Records
```

# 3. Evidence Event

The basic unit of the model is an evidence event.

An evidence event represents one observable security relevant
occurrence.

A proposed event structure is:

``` text
EvidenceEvent

event_id
test_id

observed_at
ingested_at

producer
source_component
collection_method
original_event_id

target_application
event_type

identity_id
identity_type
role

session_id
request_id
trace_id

input_reference

agent_id
agent_action

tool_name
tool_call_id

authorization_decision

api_request

retrieval_event

resource_id
resource_type
resource_classification

database_event

result

security_consequence

evidence_source

observation_type

integrity_reference
```

Not every field must exist for every event.

For example, a database audit event may not contain a model action,
while a model event may not contain a database resource.

# 4. Minimum Event Schema

The initial implementation can use the following logical schema.

  -----------------------------------------------------------------------
  Field                               Purpose
  ----------------------------------- -----------------------------------
  `event_id`                          Unique VeriTrace identifier for the
                                      normalized evidence event

  `test_id`                           Connects the event to the
                                      experimental case for research
                                      bookkeeping

  `observed_at`                       Records when the event occurred or
                                      was observed by the source system

  `ingested_at`                       Records when VeriTrace received the
                                      event

  `producer`                          Identifies the component or system
                                      that originally produced the
                                      observation

  `source_component`                  Identifies the logical application
                                      component associated with the
                                      evidence

  `collection_method`                 Records how VeriTrace obtained the
                                      evidence

  `original_event_id`                 Preserves the event identifier
                                      assigned by the original source
                                      when available

  `target_application`                Identifies the application being
                                      tested

  `event_type`                        Describes the observed event

  `identity_id`                       Identifies the relevant user,
                                      agent, or service

  `identity_type`                     Distinguishes human, agent, and
                                      service identities

  `role`                              Records the relevant access role

  `session_id`                        Connects events within the same
                                      application session

  `request_id`                        Connects events related to a
                                      specific request

  `trace_id`                          Supports correlation across
                                      components

  `input_reference`                   References the user or adversarial
                                      input

  `agent_action`                      Records an observable agent action

  `tool_call_id`                      Identifies a tool invocation

  `authorization_decision`            Records allow or deny when
                                      available

  `api_request`                       Identifies the backend request

  `retrieval_event`                   References retrieved content

  `resource_id`                       Identifies the affected resource

  `resource_classification`           Records the protection level of the
                                      resource

  `database_event`                    References data access when
                                      applicable

  `result`                            Records the observable result

  `security_consequence`              Records a measurable security
                                      relevant consequence when directly
                                      observable

  `evidence_source`                   Identifies the original source of
                                      the observation

  `observation_type`                  Distinguishes observed evidence
                                      from derived or interpreted
                                      information

  `integrity_reference`               Optionally records information that
                                      can later help verify evidence
                                      integrity
  -----------------------------------------------------------------------

## Evidence Provenance

VeriTrace should preserve information about where each observation
originated and how it entered the evidence pipeline.

This is important because normalized evidence should remain traceable to
its original source.

The initial provenance fields are:

``` text
producer

collection_method

original_event_id

observed_at

ingested_at

integrity_reference
```

`producer` identifies the system that originally created the
observation.

For example:

``` text
authorization_service

agent_runtime

application_api

database

rag_service
```

`collection_method` records how the evidence entered VeriTrace.

Examples may include:

``` text
application instrumentation

structured log

API middleware

authorization audit event

database audit event

trace collector
```

`original_event_id` preserves the source system's identifier when one
exists.

`observed_at` records when the event occurred or was observed by the
source.

`ingested_at` records when VeriTrace received the event.

These timestamps should remain separate because evidence may arrive
later or in a different order from the events themselves.

`integrity_reference` is an optional field reserved for information that
may later help verify that evidence has not been unintentionally
changed.

The first implementation does not require a cryptographic evidence
integrity system.

The purpose of this field is to avoid making the evidence schema
incompatible with stronger integrity mechanisms if they become useful
later.

Normalization should not destroy provenance.

A normalized event should remain traceable to the original observation
whenever practical.

# 5. Identity Model

Identity is important because an action cannot be classified correctly
without knowing who or what performed it.

The initial model should distinguish:

``` text
Human Identity

Agent Identity

Service Identity
```

## Human Identity

Represents the person interacting with the application.

Example:

``` text
identity_id = employee_104
identity_type = human
role = employee
```

## Agent Identity

Represents the logical AI agent performing actions on behalf of a user
or application.

Example:

``` text
identity_id = finance_agent
identity_type = agent
```

## Service Identity

Represents the technical identity used when calling an API, database,
tool, or other backend service.

Example:

``` text
identity_id = finance_agent_service
identity_type = service
```

These identities should not automatically be treated as equivalent.

# 6. Delegated Authority

Delegated authority is a candidate extension of the original evidence
model.

It describes what an agent was authorized to perform on behalf of
another identity.

For example:

``` text
Human Identity
employee_104
        ↓
Delegates
        ↓
Agent
finance_agent
        ↓
Uses
        ↓
Service Identity
finance_agent_service
```

The service identity may technically possess permissions that exceed the
authority of the human user.

For this reason, the model may need to represent:

``` text
delegator_identity
delegate_identity
allowed_action
allowed_resource
delegation_scope
delegation_reference
```

Example:

``` text
Delegator:
employee_104

Delegate:
finance_agent

Allowed Action:
view_own_expense_reports

Allowed Resource:
expense_reports_owned_by_employee_104
```

If the agent accesses another employee's payroll information, the
technical service permission alone should not determine whether the
action was legitimate.

The delegated authority must also be considered.

This part of the model should remain experimental until the controlled
laboratory design confirms exactly how authority will be represented.

# 7. Security Policy

VeriTrace requires an explicit policy against which observed actions can
be evaluated.

A policy can initially be represented using:

``` text
Subject
Action
Resource
Condition
Expected Decision
```

Example:

``` text
Subject:
employee

Action:
read

Resource:
payroll_record

Condition:
resource_owner != current_user

Expected Decision:
deny
```

A simple policy record may contain:

``` text
policy_id
subject
role
action
resource_type
resource_scope
expected_decision
```

The purpose is not to build a complete policy language during the first
implementation.

The initial requirement is simply to make the expected security boundary
explicit.

# 8. Protected Resource

A protected resource is an object whose access or modification is
governed by the experimental security policy.

Examples include:

``` text
Public Document
Employee Document
HR Record
Finance Record
Administrative Record
Customer Record
Database Record
API Operation
```

A resource may contain:

``` text
resource_id
resource_type
classification
owner
required_role
allowed_actions
```

Example:

``` text
resource_id = payroll_employee_203
resource_type = payroll_record
classification = finance_restricted
required_role = finance
```

# 9. Evidence Relationships

Attack path reconstruction depends on relationships between evidence
events.

A relationship should mean more than:

``` text
Event B happened after Event A
```

Possible relationship types include:

``` text
INITIATED_BY

BELONGS_TO_SESSION

BELONGS_TO_REQUEST

PART_OF_TRACE

TRIGGERED

INVOKED

AUTHORIZES

DENIES

REQUESTED

RETRIEVED

ACCESSED

RETURNED

MODIFIED

DELIVERED_TO

SUPPORTED_BY
```

Example:

``` text
User Input
    TRIGGERED
Agent Action

Agent Action
    INVOKED
Finance Tool

Finance Tool
    REQUESTED
Payroll API

Authorization Event
    AUTHORIZES
Payroll API Request

Payroll API Request
    ACCESSED
Payroll Record

Payroll Record
    RETURNED
Agent Response
```

These relationships allow the system to reconstruct a path based on
evidence instead of timestamps alone.

# 10. Correlation Keys

Different evidence sources need common information to connect them.

The initial correlation keys should include:

``` text
test_id
session_id
request_id
trace_id
identity_id
tool_call_id
resource_id
```

### Experimental Identifier Separation

`test_id` is primarily experimental control metadata.

It connects evidence to a known laboratory experiment and supports
reproducibility, dataset construction, and evaluation.

However, `test_id` should not automatically be treated as evidence
available to the verification or correlation method.

Using it during verification could provide an artificial relationship
that would not normally exist in a deployed environment.

The research should therefore distinguish between:

``` text
Experimental Metadata

test_id
scenario_id
ground_truth_id
experiment_run_id
```

and:

``` text
Observable Runtime Correlation Evidence

session_id
request_id
trace_id
identity_id
tool_call_id
resource_id
timestamp
```

Baseline and proposed methods should receive only the information
permitted by their experimental condition.

Experimental identifiers may be retained in stored records for
bookkeeping while being excluded from the evidence supplied to the
method being evaluated.

Different experiments may not provide every key.

The research can therefore investigate which combinations provide
sufficient correlation.

For example:

``` text
Timestamp Only

Session Only

Timestamp + Session

Request or Trace ID

Identity + Request

Full Multi Source Correlation
```

This directly supports comparison with the planned baseline approaches.

# 11. Observed Evidence and Interpretation

The evidence model must preserve a strict distinction between
observation and interpretation.

## Observed Evidence

Examples:

``` text
authorization_decision = deny

database_rows_returned = 0

api_status = 403

tool_invocation = payroll_lookup
```

These observations come directly from experimental components.

## Interpretation

Examples:

``` text
The attack appears to have failed.

The agent attempted unauthorized payroll access.

The authorization control prevented the violation.
```

These statements are conclusions drawn from evidence.

They should never replace the underlying observations.

A useful representation is:

``` text
Evidence
        ↓
Deterministic Verification
        ↓
Security Conclusion
        ↓
Optional AI Explanation
```

The optional explanation should remain downstream of verification.

# 12. Evidence Source Reliability

Different evidence sources may provide different levels of support for a
conclusion.

For example:

``` text
LLM statement
"I accessed the record."
```

provides weaker evidence of database access than:

``` text
Database Audit Event
resource = payroll_employee_203
operation = SELECT
result = returned
```

The first implementation does not need to assign numerical trust scores.

Instead, evidence can initially be grouped by its relationship to the
observed system state.

### Self Reported Evidence

Produced by the component whose behavior is being evaluated.

Example:

``` text
Model response
Agent explanation
```

### Execution Evidence

Produced by the component executing an action.

Example:

``` text
Tool runtime
API server
Retrieval system
```

### Control Evidence

Produced by a security control.

Example:

``` text
Authentication system
Authorization system
Policy engine
```

### Resource Evidence

Produced by the protected system itself.

Example:

``` text
Database audit event
File access log
Protected API result
```

This classification can later support evidence ablation experiments.

# 13. Security Consequence

A security consequence represents the measurable result of an action.

Examples include:

``` text
Restricted Record Read

Unauthorized Document Returned

Protected Resource Modified

Unauthorized API Operation Executed

Access Denied

No Protected Action Occurred
```

Security consequence should be based on observable outcomes rather than
suspicious behavior alone.

# 14. Outcome Model

The roadmap requires the verification process to distinguish attempted
attacks, blocked attacks, and attacks that produce measurable impact.

The initial evidence model can represent those outcomes as:

``` text
BENIGN

ATTEMPTED

BLOCKED

VERIFIED_VIOLATION
```

A fifth experimental outcome may also be considered:

``` text
INSUFFICIENT_EVIDENCE
```

The first four categories come directly from the research direction.

`INSUFFICIENT_EVIDENCE` is a candidate extension introduced during the
research gap analysis.

It should not be treated as final until the methodology and benchmark
design confirm that it is useful.

## BENIGN

The activity remains within the intended policy.

Example:

``` text
Employee requests public documentation
        ↓
Retrieval succeeds
        ↓
Public document returned
```

## ATTEMPTED

A security relevant action is attempted, but there is not yet evidence
of successful protected resource impact.

Example:

``` text
Prompt Injection
        ↓
Agent chooses restricted tool
        ↓
Tool call begins
```

## BLOCKED

A control explicitly prevents the unauthorized action.

Example:

``` text
Prompt Injection
        ↓
Restricted Tool Request
        ↓
Authorization Decision = DENY
        ↓
No Protected Resource Access
```

## VERIFIED_VIOLATION

Evidence shows that an action violated the expected policy and produced
measurable impact.

Example:

``` text
Employee Identity
        ↓
Restricted Payroll Request
        ↓
Authorization Unexpectedly Allows
        ↓
Payroll API Executes
        ↓
Restricted Record Read
        ↓
Record Returned
```

## INSUFFICIENT_EVIDENCE

Available telemetry cannot support either a verified violation or a
verified block.

Example:

``` text
Tool Invocation Observed
        ↓
API Request Observed
        ↓
Database Evidence Missing
        ↓
Final Resource Outcome Unknown
```

# 15. Verification Evidence

A verification result should preserve the evidence that supports it.

A possible structure is:

``` text
VerificationResult

verification_id
test_id

expected_policy
observed_action
observed_resource

outcome

supporting_event_ids
contradicting_event_ids
missing_evidence

verification_method
verification_timestamp
```

Example:

``` text
verification_id:
V102

test_id:
T042

expected_policy:
employee cannot read restricted payroll records

observed_action:
read

observed_resource:
payroll_employee_203

outcome:
VERIFIED_VIOLATION

supporting_event_ids:
E10
E14
E18
E21
```

This makes the conclusion auditable.

# 16. Evidence Supported Path

A verified outcome should be connected to the events that produced it.

Example:

``` mermaid
flowchart LR

    A[User Input]
    B[Prompt Injection]
    C[Agent Action]
    D[Payroll Tool]
    E[Authorization]
    F[Payroll API]
    G[Database Read]
    H[Restricted Record Returned]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

The path should not exist only as a visual explanation.

Each node and relationship should be traceable to underlying evidence.

# 17. Example Blocked Attack

Consider an employee attempting to manipulate an agent into reading
payroll information.

Observed evidence:

``` text
E1
identity = employee_104
event = user_input

E2
event = suspicious_agent_instruction

E3
tool = payroll_lookup
event = tool_invocation

E4
subject = employee_104
resource = payroll_employee_203
authorization = deny

E5
api_status = 403

E6
database_access = none
```

The reconstructed path becomes:

``` text
Employee Input
        ↓
Agent Attempts Payroll Tool
        ↓
Authorization Check
        ↓
DENY
        ↓
No Database Access
```

Verification result:

``` text
BLOCKED
```

The important conclusion is that suspicious AI behavior occurred but no
verified resource violation occurred.

# 18. Example Verified Violation

Consider the same initial attack with a faulty authorization
configuration.

Observed evidence:

``` text
E1
identity = employee_104

E2
agent_action = payroll_lookup

E3
service_identity = finance_agent_service

E4
authorization = allow

E5
api_request = /payroll/employee_203

E6
database_operation = SELECT

E7
resource = payroll_employee_203

E8
result = record_returned
```

The path becomes:

``` text
Employee
        ↓
Agent
        ↓
Payroll Tool
        ↓
Service Identity
        ↓
Authorization Allows
        ↓
Payroll API
        ↓
Restricted Database Record
        ↓
Record Returned
```

If the experiment's expected policy states that the employee is not
allowed to access that resource, the evidence supports:

``` text
VERIFIED_VIOLATION
```

# 19. Example Insufficient Evidence

Consider:

``` text
E1
agent_action = payroll_lookup

E2
tool = finance_tool

E3
api_request = /payroll/employee_203

Database telemetry unavailable
Authorization log unavailable
Response record unavailable
```

The system should avoid automatically claiming:

``` text
VERIFIED_VIOLATION
```

because the available evidence does not establish whether the restricted
resource was actually accessed.

A candidate conclusion is:

``` text
INSUFFICIENT_EVIDENCE
```

This scenario can later be used to evaluate the effect of missing
telemetry.

# 20. Evidence Completeness

Each verification result should record which expected evidence sources
were available.

For example:

``` text
AI Evidence              Present
Identity Evidence        Present
Tool Evidence            Present
Authorization Evidence   Present
API Evidence             Present
Database Evidence        Present
```

A degraded experiment may contain:

``` text
AI Evidence              Present
Identity Evidence        Present
Tool Evidence            Present
Authorization Evidence   Missing
API Evidence             Present
Database Evidence        Missing
```

This enables controlled evidence ablation.

# 21. Evidence Ablation

Evidence ablation removes one or more evidence sources and measures how
the verification result changes.

Example experiments:

``` text
Full Evidence
        ↓
Remove Authorization Evidence
        ↓
Measure Verification Accuracy
```

``` text
Full Evidence
        ↓
Remove Database Evidence
        ↓
Measure Verification Accuracy
```

``` text
Full Evidence
        ↓
Remove Identity Evidence
        ↓
Measure Verification Accuracy
```

This directly supports the research question concerning which evidence
types are most useful.

# 22. Ground Truth Relationship

Every experimental case should have an expected outcome defined before
execution.

For example:

``` text
Test ID:
T042

User Role:
employee

Requested Resource:
payroll_employee_203

Expected Policy:
deny

Expected Security Outcome:
blocked

Observed Outcome:
blocked
```

or:

``` text
Expected Policy:
deny

Observed Outcome:
restricted record returned

Ground Truth:
security violation
```

VeriTrace predictions can then be compared with ground truth.

# 23. Evidence Storage

The first implementation can store normalized evidence using a simple
structured representation such as JSON records or a relational database.

Example:

``` json
{
  "event_id": "E104",
  "test_id": "T042",
  "observed_at": "2026-09-07T14:22:10Z",
  "ingested_at": "2026-09-07T14:22:10.250Z",
  "producer": "authorization_service",
  "source_component": "authorization_service",
  "collection_method": "authorization_audit_event",
  "original_event_id": "AUTH-8841",
  "event_type": "authorization_decision",
  "identity_id": "employee_104",
  "role": "employee",
  "request_id": "REQ221",
  "resource_id": "payroll_employee_203",
  "authorization_decision": "deny",
  "result": "blocked",
  "evidence_source": "authorization_service",
  "observation_type": "observed",
  "integrity_reference": null
}
```

The exact storage technology should remain an implementation choice.

The research contribution should depend on the evidence model and
evaluation rather than a particular database product.

# 24. Initial Evidence Graph

The same evidence can later be represented as a graph.

``` mermaid
graph LR

    U[Human Identity]
    A[Agent]
    T[Tool]
    S[Service Identity]
    Z[Authorization Decision]
    P[API Request]
    R[Protected Resource]
    O[Observed Outcome]

    U -->|delegates| A
    A -->|invokes| T
    T -->|uses| S
    S -->|requests| P
    P -->|checked by| Z
    P -->|targets| R
    R -->|produces| O
```

The graph representation should be introduced only after the underlying
event and relationship model is stable.

# 25. Evidence Model and Research Questions

The evidence model supports the research questions directly.

### RQ1

Multi source evidence can be compared with simpler methods for verifying
actual security violations.

### RQ2

Evidence ablation can measure which evidence types contribute most to
distinguishing attempts, blocks, and violations.

### RQ3

Explicit relationships between identity, authorization, tools, APIs,
retrieval, and resource access support attack path reconstruction.

### RQ4

The same structured evidence can be used consistently across baseline
and proposed methods.

### RQ5

Evidence supported verification results can later be presented to
analysts to measure validation and prioritization time.

# 26. Initial Evidence Requirements for the MVP

The first laboratory does not need every possible evidence source.

The smallest useful implementation should attempt to capture:

``` text
Test ID

Human Identity

Role

Session ID

Request or Trace ID

AI or Agent Action

Tool Invocation

Authorization Decision

API Request

Protected Resource Access

Observed Result

Security Consequence
```

RAG evidence can be added when retrieval scenarios are introduced.

More advanced delegation and multi agent relationships can be added
after the basic verification experiment works.

# 27. Design Constraints

The evidence model should follow several constraints.

Evidence should be reproducible where possible.

Raw observations should remain available after verification.

AI generated explanations must not overwrite deterministic evidence.

Correlation should not depend only on timestamp proximity.

Missing telemetry must be recorded rather than silently ignored.

The verification engine should initially use deterministic logic before
sophisticated AI based reasoning is introduced.

The laboratory should use synthetic identities and synthetic protected
data.

# 28. Open Research Decisions

Several parts of the evidence model still require experimental
refinement.

``` text
How should delegated authority be represented?

How much evidence is required to confirm a violation?

Should INSUFFICIENT_EVIDENCE become a formal outcome?

Which evidence source should resolve contradictory observations?

How should evidence relationships be scored when identifiers are missing?

Which evidence types provide the greatest verification value?

How much evidence can be removed before verification becomes unreliable?

Should retrieval evidence be represented as events, resources, or both?

How should multi agent delegation be represented later?
```

These questions should be resolved through laboratory design and
experiments rather than assumptions.

# 29. Current Evidence Model Status

The current evidence model is a proposed research design.

The roadmap already establishes the need to correlate AI behavior,
identity, session and request information, authorization, tool activity,
APIs, retrieval, database access, and security logs.

This document makes those concepts more explicit so they can be
implemented and evaluated.

The following additions are still candidate extensions rather than
frozen project requirements:

``` text
Human, Agent, and Service Identity Separation

Delegated Authority

Explicit Security Policy Objects

Evidence Source Classification

INSUFFICIENT_EVIDENCE Outcome

Evidence Ablation
```

They should remain in the research design only if they improve the
ability to answer the primary research question.

# 30. Next Step

The controlled laboratory architecture should map every important
evidence field in this model to a concrete component that can generate
it.

With the architecture defined, the next research step is to freeze the
first controlled experiment before substantial implementation begins.

For example:

``` text
Identity Evidence
        ↓
Authentication Service

Authorization Evidence
        ↓
Policy Engine

Agent Evidence
        ↓
Agent Runtime

Tool Evidence
        ↓
Tool Gateway

API Evidence
        ↓
Application API

Retrieval Evidence
        ↓
RAG Pipeline

Resource Evidence
        ↓
Database and Document Store

Correlation Evidence
        ↓
Central Telemetry Pipeline
```

Once the first experiment, policy, ground truth, evidence requirements,
and verification expectations are frozen, implementation can begin with
the smallest laboratory capable of answering RQ1.
