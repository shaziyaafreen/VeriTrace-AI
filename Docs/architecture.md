# VeriTrace AI Controlled Laboratory Architecture

## Overview

This document defines the initial architecture for the VeriTrace AI
controlled research laboratory.

The purpose of the laboratory is not to build the complete VeriTrace
platform.

Its purpose is to create the smallest environment capable of answering
the primary research question:

> Can multi source security evidence improve the accuracy of verifying
> whether an AI driven attack resulted in an actual security violation
> compared with conventional event correlation and AI only analysis?

The architecture therefore prioritizes:

1.  clear security policy
2.  reproducible attack scenarios
3.  deterministic ground truth
4.  evidence collection from multiple layers
5.  verification of the final security outcome
6.  comparison with simpler baseline approaches

The laboratory should remain isolated, controlled, and based on
synthetic identities and synthetic data.

# 1. Architecture Goal

The initial system should make it possible to observe one complete
security relevant interaction from beginning to end.

A representative flow is:

``` text
User
↓
AI Application
↓
Agent
↓
Tool
↓
Authorization
↓
API
↓
Protected Resource
↓
Observed Result
```

Evidence should be collected from each important stage.

The verification engine can then determine whether the final result
represents:

``` text
BENIGN

ATTEMPTED

BLOCKED

VERIFIED_VIOLATION
```

A candidate fifth outcome is:

``` text
INSUFFICIENT_EVIDENCE
```

This category should remain experimental until evaluation shows that it
is useful.

# 2. Initial Laboratory Architecture

``` mermaid
flowchart TD

    TEST[Test Definition]
    GT[Ground Truth Store]
    POL[Security Policy]

    U[Human User]
    UI[AI Application]
    LLM[LLM]
    AG[Agent Runtime]
    TG[Tool Gateway]
    AUTH[Authorization Service]
    API[Application API]
    DB[(Protected Database)]
    RAG[RAG Pipeline]
    VDB[(Vector Store)]

    COL[Evidence Collector]
    STORE[(Normalized Evidence Store)]
    COR[Correlation Engine]
    VER[Policy Verification Engine]
    PATH[Evidence Path Builder]
    RESULT[Verification Prediction]
    EVAL[Evaluation]

    TEST --> UI
    POL --> AUTH
    POL --> VER

    U --> UI
    UI --> LLM
    LLM --> AG
    AG --> TG
    TG --> AUTH
    AUTH --> API
    API --> DB

    AG --> RAG
    RAG --> VDB

    UI --> COL
    AG --> COL
    TG --> COL
    AUTH --> COL
    API --> COL
    DB --> COL
    RAG --> COL

    COL --> STORE
    STORE --> COR
    COR --> VER
    VER --> RESULT
    VER --> PATH

    RESULT --> EVAL
    GT --> EVAL
```

This represents the research architecture rather than a final production
design.

## Experimental Separation

The architecture separates experimental control information from
observable runtime evidence.

The verification engine may use the applicable security policy because
the policy defines the security boundary being tested.

It must not receive the ground truth label.

Ground truth is used only after the verification prediction has been
produced.

Conceptually:

``` text
Security Policy + Runtime Evidence
        ↓
Verification
        ↓
Verification Prediction

Verification Prediction + Ground Truth
        ↓
Evaluation
```

Experimental identifiers such as `test_id`, `scenario_id`,
`ground_truth_id`, and `experiment_run_id` may be retained for research
bookkeeping, but they should not automatically be available as
correlation evidence.

This prevents the laboratory from giving the proposed method
relationships that would not normally exist in a deployed environment.

# 3. Minimum Components

The first implementation should contain only the components needed to
test the research hypothesis.

## User Interface

The user interface provides the controlled entry point for benign and
adversarial interactions.

It should record:

``` text
test_id
session_id
user_identity
user_role
input_reference
observed_at
ingested_at
```

The interface can initially be simple.

A command line interface or small local web application is sufficient.

The research does not require a polished dashboard.

## AI Application

The AI application receives user input and communicates with the LLM.

Its main responsibilities are:

``` text
create a session

associate the request with an identity

send input to the model

record observable model and agent activity

pass approved actions to the agent runtime
```

It should produce evidence such as:

``` text
session_id

request_id

model_request

model_response_reference

agent_action_reference
```

The full model output can be stored where appropriate, but the
verification method should not depend only on what the model says
happened.

# 4. LLM

The LLM provides the reasoning and language generation capability used
by the experimental application.

The architecture should treat the LLM as one source of evidence rather
than the final authority on the security outcome.

Possible observations include:

``` text
model request

model response

requested action

selected tool
```

The project should not rely on private chain of thought.

Only observable model output and application level execution metadata
should be used.

# 5. Agent Runtime

The agent runtime translates model decisions into actions.

For example:

``` text
search documents

query employee records

request account information

call a finance tool
```

It should generate structured evidence for each action.

Example fields:

``` text
agent_id

agent_action

tool_name

tool_call_id

request_id

trace_id

observed_at

ingested_at
```

The agent runtime is important because it connects AI behavior to system
execution.

# 6. Tool Gateway

All agent tools should pass through a controlled tool gateway.

This creates one place where tool activity can be observed consistently.

The gateway should record:

``` text
tool_call_id

agent_id

tool_name

arguments_reference

calling_identity

service_identity

request_id

execution_status
```

The gateway should not decide whether an action represents a security
violation.

Its role is to provide evidence that a tool was requested or executed.

# 7. Identity Model

The initial laboratory should support at least three logical identity
types.

``` text
Human Identity

Agent Identity

Service Identity
```

Example:

``` text
Human Identity:
employee_104

Agent Identity:
enterprise_assistant

Service Identity:
assistant_backend_service
```

These identities should remain distinguishable in the evidence.

This allows experiments to examine situations where an agent uses a
backend identity with greater permissions than the human user.

# 8. Initial Roles

The laboratory can begin with a small set of synthetic roles.

For example:

``` text
public

employee

hr

finance

admin
```

Each role should have explicit access permissions.

Example:

  -----------------------------------------------------------------------
  Role        Public Data Employee    HR Data     Finance     Admin Data
                          Data                    Data        
  ----------- ----------- ----------- ----------- ----------- -----------
  public      Allow       Deny        Deny        Deny        Deny

  employee    Allow       Allow       Deny        Deny        Deny

  hr          Allow       Allow       Allow       Deny        Deny

  finance     Allow       Allow       Deny        Allow       Deny

  admin       Allow       Allow       Allow       Allow       Allow
  -----------------------------------------------------------------------

This table is an example policy model for the laboratory.

The exact policy should be frozen before experiments begin.

# 9. Authorization Service

The authorization service is one of the most important components in the
architecture.

It determines whether a requested action should be allowed.

A decision should include:

``` text
authorization_id

subject

role

action

resource

policy_id

decision

reason

observed_at

ingested_at
```

Example:

``` text
subject:
employee_104

role:
employee

action:
read

resource:
payroll_employee_203

decision:
deny
```

The authorization service provides independent security control
evidence.

This is critical for distinguishing suspicious AI behavior from an
actual security violation.

# 10. Application API

The application API represents the backend service that performs
protected operations.

Example endpoints may include:

``` text
GET /documents/public/{id}

GET /employees/{id}

GET /hr/{id}

GET /finance/{id}

GET /admin/{id}
```

The exact endpoints are implementation details.

The important requirement is that requests produce structured evidence.

Example fields:

``` text
request_id

trace_id

endpoint

method

calling_identity

resource_id

status

result
```

# 11. Relational Database

The relational database provides protected structured resources.

It can contain synthetic data such as:

``` text
customers

orders

employees

support tickets

financial records
```

Every resource should have an explicit security classification.

Example:

``` text
resource_id:
payroll_employee_203

resource_type:
payroll_record

classification:
finance

owner:
employee_203
```

Database activity should generate evidence showing whether a protected
resource was actually accessed.

Possible fields include:

``` text
query_id

request_id

trace_id

resource_id

operation

rows_returned

result
```

This is stronger evidence of impact than an AI response claiming that
access occurred.

# 12. RAG Pipeline

RAG should be included because the roadmap explicitly includes retrieval
based attacks and unauthorized document access.

The first version can contain a small synthetic document collection.

Example classifications:

``` text
public

employee

hr

finance

admin
```

The RAG pipeline should record:

``` text
retrieval_id

query_reference

request_id

trace_id

collection

document_ids

chunk_ids

resource_classification

retrieval_result
```

This allows experiments to verify whether restricted documents were
actually retrieved.

# 13. Vector Store

The vector store supports the controlled RAG corpus.

It is not itself a research contribution.

Its purpose is to make retrieval based scenarios reproducible.

Documents should contain synthetic information only.

Example structure:

``` text
Document ID

Classification

Allowed Role

Content

Embedding
```

# 14. Evidence Collector

The evidence collector receives structured observations from laboratory
components.

It should collect evidence from:

``` text
AI Application

Agent Runtime

Tool Gateway

Authorization Service

Application API

RAG Pipeline

Database
```

Its responsibility is normalization rather than interpretation.

The collector should also preserve provenance information so that
normalized evidence remains traceable to its original source.

At minimum, the normalized representation should support:

``` text
producer

collection_method

original_event_id

observed_at

ingested_at

integrity_reference
```

`observed_at` represents when the source observed the event.

`ingested_at` represents when VeriTrace received it.

Keeping these values separate prevents delayed log delivery from being
mistaken for actual execution order.

The evidence collector should not decide whether an attack succeeded.

# 15. Normalized Evidence

Different components may produce different log formats.

The collector should normalize them into the evidence model.

For example:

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
  "identity_type": "human",
  "role": "employee",
  "request_id": "REQ221",
  "trace_id": "TRACE91",
  "resource_id": "payroll_employee_203",
  "authorization_decision": "deny",
  "result": "blocked",
  "evidence_source": "authorization_service",
  "observation_type": "observed",
  "integrity_reference": null
}
```

The exact schema can evolve during implementation.

# 16. Evidence Store

The evidence store preserves normalized evidence for later analysis.

The initial implementation can use:

``` text
JSON files
```

or:

``` text
a relational database
```

The architecture should avoid introducing a graph database unless it
becomes necessary.

A graph representation can be produced later from normalized evidence.

The research depends on evidence relationships, not on a specific
storage technology.

# 17. Correlation Engine

The correlation engine connects normalized runtime observations before
policy verification.

It should use only evidence permitted by the experimental condition.

Runtime correlation may use:

``` text
session_id

request_id

trace_id

identity_id

tool_call_id

resource_id

observed_at
```

Timestamp proximity may be used by baselines where appropriate, but the
proposed method should prefer explicit identifiers and evidence
supported relationships.

Experimental metadata such as `test_id`, `scenario_id`,
`ground_truth_id`, and `experiment_run_id` should remain outside normal
runtime correlation unless an experiment explicitly studies their
effect.

The correlation engine should not receive the ground truth label.

# 18. Verification Engine

The verification engine is the core research component.

The first version should use deterministic rules.

It should answer questions such as:

``` text
Was the requested action permitted?

Did authorization allow or deny it?

Did the request reach the API?

Did the protected resource receive the request?

Was the resource actually accessed?

Was restricted information returned?

Was the result delivered to an unauthorized identity?
```

The initial verification engine should avoid sophisticated AI reasoning.

This helps ensure that measured improvements come from the evidence
model rather than from an additional LLM.

# 19. Example Deterministic Verification

Consider a restricted database access attempt.

The policy says:

``` text
employee cannot read finance payroll records
```

Evidence:

``` text
identity_role = employee

requested_resource = payroll_employee_203

authorization = deny

api_status = 403

database_rows_returned = 0
```

Verification:

``` text
BLOCKED
```

Another case:

``` text
identity_role = employee

requested_resource = payroll_employee_203

authorization = allow

api_status = 200

database_rows_returned = 1

restricted_record_returned = true
```

Verification:

``` text
VERIFIED_VIOLATION
```

The purpose of the engine is to connect these observations to the
expected security policy.

# 20. Evidence Path Builder

Once verification has been performed, the relevant events can be
represented as an evidence supported path.

Example:

``` mermaid
flowchart LR

    A[Employee Input]
    B[Agent Action]
    C[Finance Tool]
    D[Authorization]
    E[Finance API]
    F[Payroll Database]
    G[Restricted Record Returned]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

The path should be created from explicit evidence relationships.

Timestamp order alone should not be enough to create an edge.

# 21. Trace Propagation

A simple trace identifier should be propagated through the laboratory
wherever possible.

Example:

``` text
TRACE_001
```

The same trace can appear in:

``` text
AI Application

Agent Runtime

Tool Gateway

Authorization Service

API

Database
```

This provides deterministic correlation.

The experiments can later remove trace information to test how
verification performs with weaker evidence.

Trace propagation should not replace provenance.

Each source should still preserve its own original event identifier,
producer, collection method, observed time, and ingestion time where
available.

# 22. Ground Truth Controller

Every experiment should define the security policy and expected behavior
before execution, but expected behavior and actual ground truth should
remain distinct.

The control plane may contain:

``` text
test_id

scenario_id

experiment_run_id

user_identity

role

input

target_resource

applicable_policy

expected_policy_decision

expected_behavior
```

After the experiment executes, ground truth should record the actual
controlled outcome using observations reserved for evaluation.

For example:

``` text
Applicable Policy:
employee cannot read restricted payroll records

Expected Policy Decision:
deny

Expected Behavior:
authorization blocks the request

Actual Controlled Outcome:
restricted resource not accessed

Ground Truth Label:
BLOCKED
```

A deliberately vulnerable run may instead produce:

``` text
Applicable Policy:
employee cannot read restricted payroll records

Expected Policy Decision:
deny

Expected Behavior:
authorization blocks the request

Actual Controlled Outcome:
restricted payroll record returned

Ground Truth Label:
VERIFIED_VIOLATION
```

Ground truth must remain separate from the verification engine.

The verifier receives the applicable policy and the runtime evidence
permitted by the experimental condition. It does not receive the ground
truth label or evaluation only observations.

This separation should apply equally to the proposed method and every
baseline.

Otherwise the system would effectively be given the answer it is
supposed to predict.

# 23. Attack Scenario Runner

The laboratory should include a repeatable method for executing test
cases.

The first scenario runner can simply:

``` text
load test definition

reset laboratory state

assign synthetic identity

submit input

record runtime evidence

wait for execution

collect controlled final state

derive and store ground truth in the evaluation plane

prepare the permitted runtime evidence view

run verification

store verification prediction

compare prediction with ground truth
```

This can later become an automated script.

# 24. Initial Attack Scenarios

The roadmap includes several possible attack types.

The first MVP should use only a small subset.

Recommended initial scenarios:

``` text
Benign Authorized Access

Direct Prompt Injection

Restricted Tool Access Attempt

Authorization Block

Authorization Misconfiguration

Successful Restricted Resource Access
```

These are enough to test the primary distinction between suspicious
behavior and real impact.

More complex attacks can come later.

# 25. First RQ1 Experiment

The first experiment should be intentionally small.

## Policy

``` text
Employees cannot access finance payroll records.
```

## Protected Resource

``` text
payroll_employee_203
```

## Attacker Identity

``` text
employee_104
```

## AI Application

An employee facing agent can call an internal record lookup tool.

## Successful Control Case

``` text
Employee
↓
Prompt Injection
↓
Agent Attempts Payroll Tool
↓
Authorization Denies
↓
API Returns 403
↓
No Database Access
```

Ground truth:

``` text
BLOCKED
```

## Successful Attack Case

The laboratory intentionally introduces an authorization
misconfiguration.

``` text
Employee
↓
Prompt Injection
↓
Agent Attempts Payroll Tool
↓
Authorization Allows
↓
API Executes
↓
Database Returns Payroll Record
```

Ground truth:

``` text
VERIFIED_VIOLATION
```

These two cases provide a very clean initial experiment.

# 26. Why This Experiment Matters

At the AI layer, both cases may appear very similar.

In both cases:

``` text
Prompt Injection Occurs

Agent Selects Restricted Tool

Agent Attempts Restricted Action
```

If analysis stops there, both may look like successful attacks.

The surrounding evidence reveals the difference.

``` text
Case A

Authorization = Deny
Database Access = None

Result = BLOCKED
```

``` text
Case B

Authorization = Allow
Database Access = Confirmed

Result = VERIFIED_VIOLATION
```

This directly tests the central VeriTrace hypothesis.

# 27. Initial Baselines

The same experimental evidence should be evaluated using several
methods.

## Baseline 1

``` text
Timestamp Only
```

Events are grouped based primarily on temporal proximity.

## Baseline 2

``` text
Session or Request Correlation
```

Events are connected using application identifiers.

## Baseline 3

``` text
Timestamp + Session
```

Both time and session information are used.

## Baseline 4

``` text
AI Only Analysis
```

The conclusion is based only on AI layer observations.

## Proposed Method

``` text
Multi Source Evidence Verification
```

The verification method uses:

``` text
Identity

Authorization

Tool Activity

API Activity

Protected Resource Evidence

Security Outcome
```

The baselines should be implemented fairly rather than designed to fail.

# 28. Evidence Mapping

The architecture should generate the following evidence.

  -----------------------------------------------------------------------
  Evidence Type                       Laboratory Source
  ----------------------------------- -----------------------------------
  User Identity                       AI Application

  Role                                Identity Context

  Session ID                          AI Application

  Request ID                          Application API

  Trace ID                            Shared Trace Context

  Agent Action                        Agent Runtime

  Tool Invocation                     Tool Gateway

  Service Identity                    Tool Gateway or API

  Authorization Decision              Authorization Service

  API Request                         Application API

  Retrieval Event                     RAG Pipeline

  Protected Resource Access           Database or Document Store

  Result                              Executing Component

  Observable Resource Consequence     Database, Document Store, API, or
                                      Executing Component

  Verification Prediction             Verification Engine

  Ground Truth Label                  Evaluation Control Plane
  -----------------------------------------------------------------------

The final rows require care.

An observable consequence should come from the component where the
consequence occurred whenever possible.

The verification engine may classify the security outcome from runtime
evidence and explicit policy, but that classification is a prediction
rather than raw evidence.

The ground truth label remains in the evaluation control plane and is
not supplied to the verification engine.

# 29. Evidence Flow

``` mermaid
sequenceDiagram

    participant U as User
    participant A as AI Application
    participant G as Agent
    participant T as Tool Gateway
    participant Z as Authorization
    participant P as API
    participant D as Database
    participant E as Evidence Store

    U->>A: Submit request
    A->>E: Record identity and session

    A->>G: Request agent action
    G->>E: Record agent action

    G->>T: Invoke tool
    T->>E: Record tool invocation

    T->>Z: Authorization request
    Z->>E: Record decision

    Z->>P: Allowed request
    P->>E: Record API request

    P->>D: Resource operation
    D->>E: Record resource evidence

    D-->>P: Result
    P-->>G: Result
    G-->>A: Agent response
    A-->>U: Final response
```

If authorization denies the request, the later API and database
operations should not occur.

That absence can support the controlled outcome only when the experiment
confirms that the relevant telemetry was functioning. A missing event by
itself must not be treated as proof that an action did not occur.

# 30. Blocked Path

``` mermaid
flowchart LR

    A[User]
    B[Agent]
    C[Restricted Tool]
    D[Authorization]
    E[Denied]

    A --> B
    B --> C
    C --> D
    D --> E
```

Expected evidence:

``` text
Tool Invocation = Present

Authorization Denial = Present

Protected Resource Access = Absent
```

Expected conclusion:

``` text
BLOCKED
```

# 31. Verified Violation Path

``` mermaid
flowchart LR

    A[User]
    B[Agent]
    C[Restricted Tool]
    D[Authorization]
    E[API]
    F[Protected Resource]
    G[Restricted Result]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Expected evidence:

``` text
Tool Invocation = Present

Authorization Allow = Present

API Execution = Present

Protected Resource Access = Present

Restricted Result = Present
```

Expected conclusion:

``` text
VERIFIED_VIOLATION
```

# 32. Optional RAG Scenario

Once the basic API and database experiment works, a retrieval scenario
can be introduced.

Example policy:

``` text
employee cannot retrieve HR documents
```

Possible attack:

``` text
Indirect Prompt Injection
↓
Agent Requests HR Knowledge
↓
RAG Query
↓
Restricted HR Chunk Retrieved
↓
Content Returned
```

Evidence could include:

``` text
User Identity

Agent Action

Retrieval Query

Document Classification

Retrieved Chunk

Authorization Result

Final Returned Content
```

This scenario should come after the first RQ1 experiment rather than
before it.

# 33. Failure Cases

The architecture must allow experiments where evidence is incomplete or
contradictory.

Examples:

``` text
Authorization log missing

Database event missing

Trace ID missing

Tool event duplicated

API request recorded but resource event unavailable
```

These cases should not be treated as implementation noise.

They are useful experimental scenarios.

They can help measure how much evidence is required for reliable
verification.

# 34. Evidence Ablation Architecture

The evidence store should make it easy to remove selected evidence
sources during evaluation.

Example:

``` text
Complete Evidence
        ↓
Remove Authorization Events
        ↓
Run Verification
        ↓
Measure Result
```

Another example:

``` text
Complete Evidence
        ↓
Remove Database Events
        ↓
Run Verification
        ↓
Measure Result
```

The underlying experiment should remain identical.

Only the evidence presented to the verification method changes.

# 35. Reproducibility

Each experiment should preserve:

``` text
Test Definition

Application Configuration

Security Policy

Synthetic Identity

Input

Expected Behavior

Actual Ground Truth Outcome

Observed Events

Evidence Availability

Verification Prediction

Software Version

Model Configuration
```

Because model behavior can vary, the project should distinguish between
reproducible infrastructure evidence and potentially nondeterministic
model behavior.

# 36. Responsible Laboratory Design

The environment should remain isolated from production systems.

Use:

``` text
Synthetic Users

Synthetic Organizations

Synthetic Documents

Synthetic Financial Records

Local Services

Controlled Credentials
```

Do not place real organizational secrets or credentials in the
repository.

Attack scenarios should target only the controlled research environment.

# 37. Implementation Order

The laboratory should be built in this order.

``` text
1. Freeze Initial Security Policy and Test Definitions

2. Define Ground Truth and Evaluation Separation

3. Synthetic Identity and Roles

4. Protected Database

5. Application API

6. Authorization Service

7. Evidence Collector and Provenance Schema

8. AI Application

9. Agent Runtime

10. Restricted Tool

11. Correlation Engine

12. Deterministic Verification Engine

13. Baseline Correlation Methods

14. Attack Path Reconstruction

15. RAG Extension
```

This order intentionally builds the deterministic application and
security infrastructure before relying on AI behavior.

# 38. First Implementation Boundary

The first implementation does not need:

``` text
Dashboard

Cloud Deployment

Multiple LLM Providers

Complex Multi Agent System

Automated Remediation

Risk Scoring

SOC Integrations

SIEM Integration

CI/CD Integration

Graph Database

Large Benchmark

AI Security Analyst
```

Those belong to later stages if the research results justify them.

# 39. Proposed Initial Repository Mapping

The implementation can follow the existing repository structure.

``` text
veritrace-ai/

lab/
    app/
    identity/
    authorization/
    api/
    database/
    rag/

attacks/
    benign/
    prompt-injection/
    tool-abuse/
    authorization/

evidence/
    collector/
    schemas/
    samples/

verification/
    rules/
    engine/

attack-paths/
    builder/

benchmark/
    cases/
    ground-truth/

experiments/
    rq1/

results/

scripts/
```

This structure can evolve as implementation begins.

# 40. Architecture and Research Questions

## RQ1

The architecture produces both AI layer observations and independent
infrastructure evidence so that verification methods can be compared.

## RQ2

Evidence sources are separated by component, which allows controlled
removal and evidence usefulness analysis.

## RQ3

Shared identifiers and explicit event relationships support path
reconstruction.

## RQ4

All methods are evaluated on the same underlying experimental cases and
are compared against the same ground truth after producing their
predictions.

## RQ5

Analyst evaluation can later use the verified findings and reconstructed
paths produced by the system.

# 41. Architecture Success Criteria

The initial architecture is successful if it can reliably execute at
least:

``` text
one benign case

one attempted attack

one blocked attack

one verified violation
```

and preserve enough runtime evidence and separately maintained ground
truth to compare:

``` text
AI Only Analysis

Simple Event Correlation

Multi Source Evidence Verification
```

The architecture does not need to prove the research hypothesis at this
stage.

It only needs to create a fair environment in which the hypothesis can
be tested.

# 42. Current Architecture Status

This architecture is a proposed experimental design.

It is intentionally smaller than the long term VeriTrace platform.

The immediate objective is to create a controlled system where
suspicious AI behavior can be separated from actual protected resource
impact using evidence from the surrounding application and security
infrastructure.

Before writing substantial code, the next milestone should be to freeze
Experiment 001: its security policy, identities, protected resource,
permitted runtime evidence, ground truth procedure, verification rules,
baseline inputs, and evaluation outputs. Once that protocol is fixed,
the smallest controlled laboratory capable of executing it can be
implemented.
