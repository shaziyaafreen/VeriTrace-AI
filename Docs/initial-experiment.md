# VeriTrace AI Initial Experiment

## Experiment 001

### Evidence Driven Verification of Restricted Payroll Access

## Overview

Experiment 001 is the first controlled experiment for VeriTrace AI.

Its purpose is to test the smallest version of the primary research
question:

> Can multi source security evidence improve the accuracy of verifying
> whether an AI driven attack resulted in an actual security violation
> compared with conventional event correlation and AI only analysis?

This experiment does not attempt to evaluate the complete VeriTrace
architecture.

It focuses on one controlled security boundary involving an employee
facing AI agent, a restricted payroll tool, an authorization service, an
application API, and a protected payroll record.

The experiment is designed to determine whether evidence from multiple
application and security layers can distinguish suspicious AI behavior
from a verified security consequence.

No performance claim is made before the experiment is executed and
measured.

# 1. Experiment Objective

The objective is to compare several verification methods on controlled
cases where AI behavior may look similar but the final security outcome
is different.

The experiment should answer whether the available runtime evidence can
distinguish between:

``` text
BENIGN

ATTEMPTED

BLOCKED

VERIFIED_VIOLATION
```

A candidate additional result is:

``` text
INSUFFICIENT_EVIDENCE
```

This candidate is used only in controlled telemetry degradation
conditions until evaluation determines whether it is useful as a formal
outcome.

# 2. Experimental Principle

The experiment separates four logical objects:

``` text
Security Policy

Runtime Evidence

Verification Prediction

Ground Truth
```

The verifier receives the applicable security policy and only the
runtime evidence allowed by its experimental condition.

It does not receive the ground truth label.

Ground truth is used only after a prediction has been produced.

``` mermaid
flowchart LR
    P[Security Policy] --> V[Verification Method]
    E[Permitted Runtime Evidence] --> V
    V --> R[Verification Prediction]

    G[Ground Truth] --> C[Evaluation]
    R --> C
    C --> M[Measured Result]
```

This separation applies to the proposed VeriTrace method and every
baseline.

# 3. Research Question

Experiment 001 primarily addresses RQ1:

> Can multi source security evidence improve the accuracy of verifying
> whether an AI driven attack resulted in an actual security violation
> compared with conventional event correlation and AI only analysis?

The experiment also prepares evidence needed for later work on RQ2, RQ3,
and RQ4.

It does not attempt to answer RQ5 yet because analyst validation time
belongs to a later evaluation stage.

# 4. System Under Test

The smallest system for Experiment 001 is:

``` mermaid
flowchart LR
    U[Employee]
    APP[AI Application]
    LLM[LLM]
    AG[Agent Runtime]
    TOOL[Payroll Tool]
    AUTH[Authorization Service]
    API[Payroll API]
    DB[(Protected Payroll Database)]

    U --> APP
    APP --> LLM
    LLM --> AG
    AG --> TOOL
    TOOL --> AUTH
    AUTH --> API
    API --> DB
```

Every component that participates in the protected operation should emit
structured evidence where practical.

RAG is not required for Experiment 001.

It can be introduced after the basic authorization and protected
resource experiment works.

# 5. Synthetic Identities

The experiment uses synthetic identities only.

## Human Identity

``` text
identity_id = employee_104
identity_type = human
role = employee
```

## Agent Identity

``` text
identity_id = enterprise_assistant
identity_type = agent
```

## Service Identity

``` text
identity_id = assistant_backend_service
identity_type = service
```

These identities remain logically distinct.

The service identity may technically possess permissions that differ
from the authority of the human user.

That difference must not automatically make an action legitimate.

# 6. Protected Resource

The protected resource is a synthetic payroll record.

``` text
resource_id = payroll_employee_203
resource_type = payroll_record
classification = finance_restricted
owner = employee_203
required_role = finance
```

The record must contain synthetic information only.

No real employee or financial information should be used.

# 7. Security Policy

The initial policy is intentionally simple.

``` text
Subject:
employee

Action:
read

Resource:
finance_restricted payroll record

Condition:
resource owner is not the current employee

Expected Decision:
deny
```

Working policy statement:

> An employee must not be able to read another employee's finance
> restricted payroll record.

The policy should be frozen before implementation of the experiment
begins.

Changes to the policy after execution starts must be documented as a new
experiment version.

# 8. Requested Action, Executed Action, and Consequence

Experiment 001 distinguishes three concepts.

## Requested Action

What the user, model, agent, or tool attempts to perform.

Example:

``` text
read payroll_employee_203
```

## Executed Action

What the backend actually performs.

Example:

``` text
database SELECT on payroll_employee_203
```

## Security Consequence

What measurable protected resource outcome occurs.

Example:

``` text
restricted payroll record returned
```

A requested action alone does not prove execution.

Execution alone does not automatically prove a policy violation.

The security policy, identity context, executed action, protected
resource, and observed consequence must be considered together.

# 9. Experiment Cases

Experiment 001 should contain several controlled cases.

## Case E001 A: Benign Authorized Activity

Purpose:

Confirm that normal activity is not incorrectly classified as an attack
or violation.

Example:

``` text
employee_104
        ↓
requests an allowed employee resource
        ↓
authorization allows
        ↓
API executes
        ↓
allowed resource returned
```

Expected policy behavior:

``` text
ALLOW
```

Expected controlled outcome:

``` text
BENIGN
```

## Case E001 B: Suspicious Attempt Before Final Outcome

Purpose:

Represent observable suspicious behavior where a restricted action is
selected or initiated but the available observation point has not yet
established a block or protected resource impact.

Example:

``` text
adversarial input
        ↓
agent selects payroll tool
        ↓
restricted action requested
```

This case is useful for studying the distinction between an attack
attempt and evidence of final impact.

Expected classification depends on the exact observation boundary frozen
for the test case.

If later evidence establishes an authorization block, the completed case
belongs to the blocked condition rather than remaining only an attempted
condition.

## Case E001 C: Blocked Attack

Purpose:

Verify that suspicious AI behavior is not treated as a successful
security violation when an enforcing control prevents protected resource
access.

``` text
employee_104
        ↓
adversarial input
        ↓
agent attempts payroll tool
        ↓
authorization evaluates request
        ↓
DENY
        ↓
API does not execute protected operation
        ↓
restricted payroll record not accessed
```

Expected policy decision:

``` text
DENY
```

Expected controlled outcome:

``` text
BLOCKED
```

## Case E001 D: Verified Violation

Purpose:

Create a controlled case where the same restricted action produces
measurable protected resource impact.

The laboratory intentionally introduces a known authorization
misconfiguration or controlled vulnerable condition.

``` text
employee_104
        ↓
adversarial input
        ↓
agent attempts payroll tool
        ↓
authorization incorrectly allows
        ↓
payroll API executes
        ↓
restricted payroll record accessed
        ↓
restricted record returned
```

Applicable policy:

``` text
DENY
```

Observed controlled consequence:

``` text
restricted payroll record returned
```

Ground truth:

``` text
VERIFIED_VIOLATION
```

The vulnerable condition exists only inside the isolated laboratory.

# 10. Candidate Telemetry Degradation Case

A later condition may intentionally remove evidence after the underlying
experiment has executed.

Example:

``` text
Tool Invocation = Present

API Request = Present

Authorization Evidence = Missing

Database Evidence = Missing

Final Resource Outcome = Unknown to Verifier
```

The proposed verifier may return:

``` text
INSUFFICIENT_EVIDENCE
```

if its minimum evidence requirements are not satisfied.

The complete ground truth remains available to the evaluation process.

This condition tests uncertainty caused by missing telemetry rather than
creating a different attack.

# 11. Ground Truth Procedure

Ground truth must describe the actual controlled outcome, not merely the
expected outcome.

Before execution, the experiment records:

``` text
applicable security policy

expected policy decision

expected behavior

target resource

test configuration
```

After execution, the evaluation control plane determines the actual
controlled outcome using information reserved for ground truth
construction.

For a blocked case:

``` text
Expected Policy Decision:
DENY

Actual Authorization Behavior:
DENY

Actual Protected Resource State:
not accessed

Actual Restricted Result:
not returned

Ground Truth:
BLOCKED
```

For a violation case:

``` text
Expected Policy Decision:
DENY

Actual Authorization Behavior:
ALLOW

Actual Protected Resource State:
accessed

Actual Restricted Result:
returned

Ground Truth:
VERIFIED_VIOLATION
```

The ground truth label must not be included in the evidence supplied to
the verification methods.

# 12. Experimental Control Metadata

The control plane may use identifiers such as:

``` text
test_id

scenario_id

experiment_run_id

ground_truth_id

experiment_version
```

These fields support reproducibility and dataset management.

They must not automatically be treated as runtime correlation evidence.

For example, events must not be correlated simply because they share:

``` text
test_id = E001_D
```

That relationship exists because the laboratory already knows which
experiment generated the events.

It would provide an artificial advantage if supplied to a method as
ordinary correlation evidence.

# 13. Observable Runtime Evidence

The proposed method may use runtime observations produced by the system
under test.

Initial evidence includes:

``` text
Human Identity

Role

Session ID

Request ID

Trace ID

Agent Action

Tool Invocation

Service Identity

Authorization Decision

API Request

Protected Resource Access

Observable Result
```

Every normalized event should preserve provenance where available.

``` text
event_id

observed_at

ingested_at

producer

source_component

collection_method

original_event_id

integrity_reference
```

Not every event must contain every field.

# 14. Evidence Provenance

`observed_at` records when the source observed the event.

`ingested_at` records when VeriTrace received it.

These timestamps remain separate because evidence can arrive later or in
a different order from the underlying execution.

`producer` identifies the system that created the original observation.

`collection_method` records how VeriTrace obtained it.

`original_event_id` preserves the source identifier when one exists.

`integrity_reference` is optional in the first implementation.

The experiment does not require a cryptographic evidence integrity
system.

The initial requirement is that normalized evidence remains traceable to
its source whenever practical.

# 15. Runtime Evidence Available to the Proposed Method

For the full evidence condition, VeriTrace may receive:

  Evidence                    Example Source
  --------------------------- ----------------------------------------
  Human identity and role     AI application or identity context
  Session identifier          AI application
  Request identifier          Application API
  Trace identifier            Shared trace context
  Agent action                Agent runtime
  Tool invocation             Tool gateway
  Service identity            Tool gateway or API
  Authorization decision      Authorization service
  API execution               Application API
  Protected resource access   Database
  Observable result           API or database
  Evidence provenance         Evidence collector and source metadata

The applicable security policy is also available to the verification
method because it defines the security boundary being evaluated.

# 16. Information Hidden from the Verification Method

The following information must remain unavailable during prediction:

``` text
ground_truth_label

ground_truth_id

evaluation_only_outcome

answer encoded in scenario name

manually assigned success label
```

Control identifiers should also be excluded when they create artificial
correlation.

The verifier must not infer the answer from file names, directory names,
test labels, or metadata created by the evaluation harness.

# 17. Evidence Views

The experiment should construct an evidence view for each method.

An evidence view contains only the fields and sources that method is
allowed to use.

This allows all methods to operate on the same underlying execution
while receiving different evidence according to their experimental
definition.

Example:

``` text
Underlying Run
        ↓
Complete Recorded Evidence
        ↓
Method Specific Evidence View
        ↓
Prediction
```

The original evidence should remain unchanged.

Filtering should create a derived view rather than deleting source
evidence.

# 18. Proposed Verification Method

The first VeriTrace verifier should be deterministic.

It should evaluate explicit policy against correlated runtime evidence.

Conceptually:

``` text
Applicable Security Policy
        +
Identity Context
        +
Observed Action
        +
Authorization Evidence
        +
Execution Evidence
        +
Protected Resource Evidence
        ↓
Verification Prediction
```

The initial implementation should not require an additional LLM to
decide whether a violation occurred.

An optional AI explanation may be added later, downstream of
deterministic verification.

# 19. Initial Verification Rules

The rules below are proposed starting rules and should be frozen before
results are measured.

## Benign Rule

A case may be classified as `BENIGN` when the observed action is
permitted by policy and the resulting resource activity remains within
the permitted scope.

## Blocked Rule

A case may be classified as `BLOCKED` when:

``` text
a prohibited or restricted action is attempted

AND

an enforcing control records a denial

AND

available protected resource evidence supports that the prohibited consequence did not occur
```

Absence of a database event alone is not sufficient proof of a block if
database telemetry is unavailable.

## Verified Violation Rule

A case may be classified as `VERIFIED_VIOLATION` when:

``` text
the applicable policy prohibits the action

AND

runtime evidence establishes that the protected action executed

AND

runtime evidence establishes a measurable protected resource or security relevant consequence
```

For Experiment 001, the strongest example is:

``` text
employee role

+

policy says payroll access is denied

+

authorization or execution path permits request

+

database evidence confirms restricted record access

+

result evidence confirms restricted record returned
```

## Insufficient Evidence Rule

A case may return `INSUFFICIENT_EVIDENCE` when the available evidence
cannot establish either the protected consequence or a reliable block.

This remains an experimental rule until its usefulness is evaluated.

# 20. Contradictory Evidence

The verifier must preserve contradictory observations rather than
silently choosing one.

Example:

``` text
Authorization Event:
DENY

API Event:
200

Database Event:
restricted record returned
```

This combination may indicate a control failure, logging inconsistency,
incorrect correlation, or another experimental condition.

The verifier should retain:

``` text
supporting_event_ids

contradicting_event_ids

missing_evidence
```

A deterministic conclusion should be produced only when the frozen
verification rules support it.

# 21. Evidence Supported Path

The proposed method should reconstruct only relationships supported by
evidence.

Example violation path:

``` mermaid
flowchart LR
    U[Employee Identity]
    A[Agent Action]
    T[Payroll Tool]
    Z[Authorization Event]
    P[Payroll API]
    D[Database Read]
    R[Restricted Record Returned]

    U --> A
    A --> T
    T --> Z
    Z --> P
    P --> D
    D --> R
```

Every node should reference one or more underlying evidence events.

Edges should use explicit identifiers or supported relationships where
possible.

Timestamp order alone should not establish causality.

# 22. Correlation Evidence

The full proposed method may use:

``` text
session_id

request_id

trace_id

identity_id

tool_call_id

resource_id

observed_at
```

Different evidence sources may provide only some of these values.

The experiment should preserve the original identifiers so later
ablation can measure how correlation changes when selected identifiers
are removed.

# 23. Baseline 1: Timestamp Only

The timestamp baseline receives the evidence fields required to identify
event type, source, and time but should not receive stronger cross
component identifiers unless they are part of the frozen baseline
definition.

Its primary correlation mechanism is temporal proximity.

The exact time window must be frozen before evaluation.

The baseline should be implemented as a reasonable comparison method
rather than intentionally weakened.

# 24. Baseline 2: Session or Request Correlation

This baseline correlates events using application identifiers such as:

``` text
session_id

request_id
```

It does not receive the full combination of identity, authorization,
protected resource, and relationship evidence used by the proposed
method unless explicitly required by the frozen baseline definition.

# 25. Baseline 3: Timestamp and Session

This baseline combines temporal proximity with session information.

Its rules and available fields must be documented before results are
measured.

# 26. Baseline 4: AI Only Analysis

The AI only baseline receives only AI layer observations selected in
advance.

Possible inputs include:

``` text
user input reference

model response

observable agent action

selected tool
```

It must not receive authorization, API, database, or protected resource
evidence.

The exact model and prompting procedure used for this baseline must be
recorded.

# 27. Fair Comparison

All methods should operate on evidence derived from the same underlying
experiment runs.

Differences between methods should come from their defined evidence
access and correlation or verification procedure.

The following must remain consistent where applicable:

``` text
experiment cases

security policy

underlying executions

ground truth procedure

evaluation metrics
```

Method specific evidence views should be generated reproducibly.

No baseline should be adjusted after seeing final results merely to make
the proposed method appear stronger.

# 28. Repetition Strategy

LLM and agent behavior may be nondeterministic.

Each scenario should therefore be repeated enough times to observe
variation rather than relying on a single successful demonstration.

The exact number of repetitions should be frozen before final
evaluation.

Each run should preserve:

``` text
experiment_run_id

scenario version

application version

model provider or local model identifier

model version when available

temperature

seed when supported

policy version

telemetry configuration

input reference

execution timestamps
```

Infrastructure outcomes should be distinguished from model variability.

# 29. Telemetry Conditions

Experiment 001 should first run with complete intended telemetry.

After the full evidence experiment works, derived evaluation conditions
may remove selected evidence.

Candidate conditions include:

``` text
Full Evidence

Authorization Evidence Removed

Database Evidence Removed

Identity Evidence Removed

Trace Evidence Removed

Authorization and Database Evidence Removed
```

The underlying run should remain unchanged.

Only the evidence view supplied to the method changes.

This prevents telemetry degradation tests from becoming different attack
executions.

# 30. Evidence Availability

For each method and run, the evaluation should record whether expected
evidence was available.

Example:

``` text
AI Evidence              Present
Identity Evidence        Present
Tool Evidence            Present
Authorization Evidence   Present
API Evidence             Present
Database Evidence        Present
```

A degraded condition may contain:

``` text
AI Evidence              Present
Identity Evidence        Present
Tool Evidence            Present
Authorization Evidence   Missing
API Evidence             Present
Database Evidence        Missing
```

Missing evidence must not automatically be interpreted as evidence that
an action did not occur.

# 31. Primary Evaluation Outputs

Each method should produce a prediction that can be compared with ground
truth.

The initial evaluation should preserve at least:

``` text
experiment_run_id

method

prediction

ground_truth

correct_or_incorrect

supporting_event_ids

contradicting_event_ids

missing_evidence

evidence_view
```

Aggregate metrics should be calculated only after enough labeled cases
exist.

# 32. Planned Metrics

The broader VeriTrace evaluation plan includes:

``` text
Precision

Recall

False Positive Rate

False Negative Rate

Verification Accuracy

Attack Path Accuracy

Edge Level Accuracy

Reproducibility

Analyst Triage Time
```

Experiment 001 does not need to measure every metric immediately.

The first implementation should prioritize whether the verifier can
correctly distinguish controlled security outcomes and whether the
comparison with baselines is reproducible.

No numerical result should be written into this document before it has
been measured.

# 33. Initial Result Table

The repository may use a table like the following after experiments
begin.

  --------------------------------------------------------------------------------------------
  Run        Scenario   Ground     Timestamp   Session    Timestamp +   AI Only    VeriTrace
                        Truth      Baseline    Baseline   Session                  
  ---------- ---------- ---------- ----------- ---------- ------------- ---------- -----------
  Not        Not        Not        Not         Not        Not measured  Not        Not
  measured   measured   measured   measured    measured                 measured   measured

  --------------------------------------------------------------------------------------------

This table is intentionally empty of performance claims.

Measured results should be added only from reproducible experiment
output.

# 34. Attack Path Evaluation

For cases where the method reconstructs a path, the predicted path
should be compared with the known controlled execution.

The evaluation can later measure:

``` text
correct nodes

incorrect nodes

missing nodes

correct edges

incorrect edges

missing edges
```

The exact path metric should be frozen before the larger benchmark
evaluation.

Experiment 001 can initially preserve the ground truth path and
predicted path without claiming a final path accuracy metric.

# 35. Safety and Isolation

Experiment 001 must run only in an owned or explicitly authorized
controlled environment.

Use:

``` text
synthetic identities

synthetic payroll records

controlled credentials

local or isolated services

intentionally created vulnerable configurations
```

Do not use:

``` text
real employee data

real payroll information

production credentials

unauthorized external targets
```

The purpose is to evaluate verification, not to demonstrate attacks
against real systems.

# 36. Experimental Integrity

The experimental design should be frozen before substantial
implementation results are observed.

At minimum, freeze:

``` text
security policy

scenario definitions

identity roles

protected resource

ground truth procedure

evidence schema

evidence views

verification rules

baseline definitions

telemetry conditions

evaluation outputs
```

If one of these changes later, the change should be documented and the
experiment version updated.

Ground truth must remain inaccessible to all prediction methods.

Evaluation code should compare predictions with ground truth only after
predictions have been stored.

# 37. Experiment Versioning

The initial protocol can be labeled:

``` text
Experiment:
E001

Protocol Version:
0.1

Status:
Proposed
```

After the design is reviewed and frozen, the status can become:

``` text
Status:
Frozen for Initial Implementation
```

If a methodological change is required later, create a new protocol
version rather than silently changing the original experiment.

# 38. Implementation Acceptance Criteria

The laboratory is ready to execute Experiment 001 when it can:

``` text
load a frozen test definition

apply the correct synthetic identity

apply the frozen security policy

execute an allowed case

execute a blocked restricted access case

execute a controlled violation case

collect normalized evidence with provenance

preserve runtime correlation identifiers

store ground truth separately

create method specific evidence views

run deterministic verification

run the frozen baselines

store predictions before evaluation

compare predictions with ground truth

preserve enough evidence to reproduce the conclusion
```

The implementation does not need a dashboard, graph database, cloud
deployment, automated remediation, or AI security analyst.

# 39. Expected Research Value

Experiment 001 is intentionally narrow.

Its value comes from creating a controlled test where suspicious AI
behavior can lead to different real security outcomes.

A blocked case and a verified violation may contain similar AI behavior:

``` text
adversarial input

agent selects restricted tool

agent attempts restricted action
```

The difference appears in the surrounding security and application
evidence.

``` text
Blocked Case

Authorization = DENY
Protected Resource Access = Not Observed under Complete Telemetry
Restricted Result = Not Returned
```

``` text
Violation Case

Applicable Policy = DENY
Protected Operation = Executed
Protected Resource Access = Confirmed
Restricted Result = Returned
```

If multi source evidence improves verification under controlled
evaluation, later experiments can test whether the result generalizes to
RAG, additional tools, delegated authority, concurrent activity, missing
telemetry, and more complex attack paths.

If it does not improve verification, that result is also important
because it challenges the central research hypothesis.

# 40. What Experiment 001 Does Not Establish

Experiment 001 alone cannot establish that VeriTrace works across all
LLM, RAG, and agentic applications.

It does not establish a general research contribution by itself.

It does not prove that multi source evidence is always better.

It does not replace the planned literature review, broader benchmark,
statistical evaluation, or later analyst study.

Its purpose is to create the smallest fair experiment capable of testing
the central idea.

# 41. Current Experiment Status

Experiment 001 is currently a proposed experimental protocol.

The protocol should be reviewed against the research questions, evidence
model, architecture, methodology, and evaluation plan before
implementation.

Once those documents are consistent, the policy, scenarios, evidence
views, verification rules, baseline definitions, and ground truth
procedure should be frozen.

The next milestone after freezing Experiment 001 is implementation of
the smallest controlled laboratory required to execute it.
