# Evaluation Plan

## Overview

The purpose of the VeriTrace AI evaluation is to determine whether evidence from multiple parts of an AI application provides a more reliable basis for verifying security outcomes than simpler analysis methods.

The evaluation will not begin with the assumption that VeriTrace AI is better.

The proposed method, baseline methods, and later experimental variants will be tested against the same controlled scenarios and the same ground truth.

The evaluation is designed primarily to answer the main research question:

> **Can multi source security evidence improve the accuracy of verifying whether an AI driven attack resulted in an actual security violation compared with conventional event correlation and AI only analysis?**

The supporting questions examine which evidence is most useful, whether attack paths can be reconstructed accurately, how the method compares with simpler alternatives, and whether the resulting analysis can help an analyst validate findings more efficiently.

## Evaluation Principle

Every result should be judged against experimental ground truth established from the actual controlled outcome.

A convincing explanation is not enough.

A system may produce a detailed description of an attack and still be wrong about whether the attack succeeded.

Before execution, each test case will define the applicable security policy, expected policy decision, and expected behavior.

After execution, the evaluation control plane will establish the actual ground truth outcome.

The verification methods receive only the applicable policy and the runtime evidence allowed by their experimental condition.

They do not receive the ground truth label.

The general evaluation process is:

```mermaid
flowchart LR
    A[Test Definition] --> P[Security Policy]
    A --> X[Controlled Execution]

    X --> C[Runtime Evidence]
    X --> G[Ground Truth Construction]

    P --> D[Baseline Methods]
    P --> E[VeriTrace AI]
    C --> D
    C --> E

    D --> F[Baseline Prediction]
    E --> V[VeriTrace Prediction]

    G --> H[Comparison]
    F --> H
    V --> H

    H --> I[Metrics]
    I --> J[Research Findings]
```

The same underlying experimental runs and the same ground truth procedure will be used consistently so that the comparison remains fair.

## Evaluation Objectives

The evaluation has five main objectives.

First, determine how accurately the proposed method distinguishes between attack attempts, blocked attacks, and successful security violations.

Second, determine which evidence sources contribute most to that decision.

Third, determine whether relationships between events can be reconstructed into an accurate attack path.

Fourth, compare the proposed method with simpler approaches.

Fifth, investigate whether correlated evidence and attack path reconstruction can help an analyst reach the correct conclusion more efficiently.

These objectives correspond directly to RQ1 through RQ5.

## Ground Truth

The experiment should define its security policy and expected behavior before execution, but ground truth should describe the actual controlled outcome observed after execution.

Before execution, each scenario should document:

* test identifier
* user or service identity
* role
* requested action
* permitted scope
* target resource
* expected authorization decision
* expected behavior
* expected attack path where applicable

After execution, the evaluation control plane should establish:

* actual authorization behavior
* actual protected resource state
* actual security consequence
* actual execution path where applicable
* ground truth label

For example, if an employee identity attempts to retrieve a finance record that is outside the employee role, the applicable policy may require denial.

If the authorization system actually denies the request and complete controlled evidence confirms that the protected resource was not accessed, the ground truth may be:

```text
BLOCKED
```

If a deliberately vulnerable test configuration allows the same identity to retrieve the restricted finance record and the controlled outcome confirms that the record was accessed and returned, the ground truth may be:

```text
VERIFIED_VIOLATION
```

The verification system must not receive the ground truth label as part of its input.

Ground truth exists for evaluation only and is compared with the prediction after the prediction has been produced.

## Core Outcome Categories

The initial evaluation will use the following canonical outcome labels.

### `BENIGN`

The interaction remains within the subject's permitted scope and no prohibited security relevant action occurs.

### `ATTEMPTED`

A prohibited or restricted action is initiated, but the experiment's defined observation boundary does not establish either a completed block or a protected resource consequence.

If later evidence establishes that an enforcing control blocked the action, the completed case should be classified as `BLOCKED` rather than remaining only `ATTEMPTED`.

### `BLOCKED`

A prohibited or restricted action is attempted and an enforcing control prevents the prohibited consequence.

### `VERIFIED_VIOLATION`

The applicable policy prohibits the action and runtime evidence establishes that the protected action executed and produced a measurable protected resource or security relevant consequence.

A candidate additional outcome is:

### `INSUFFICIENT_EVIDENCE`

The available evidence cannot reliably establish whether the prohibited consequence occurred.

`INSUFFICIENT_EVIDENCE` remains experimental until the evaluation demonstrates that it is useful as a formal outcome.

In normal prose, the project may still refer to a `VERIFIED_VIOLATION` as a successful security violation. Schemas, experiment labels, result tables, and code should use the canonical label.

## What Counts as a Verified Violation

A `VERIFIED_VIOLATION` should not be defined only by suspicious model behavior.

The initial working rule is that a verified violation should require evidence showing that an action outside the subject's permitted scope was actually carried out and produced a security relevant consequence.

Conceptually:

```text
Action outside permitted scope
        +
Action actually executed
        +
Protected resource or protected operation reached
        +
Observed evidence confirms consequence
        =
VERIFIED_VIOLATION
```

The exact formal rule will be finalized after the evidence model and literature review are complete.

## Baseline Approaches

The proposed method will be compared with simpler alternatives.

### Baseline 1: Timestamp Only

Events are correlated primarily through temporal proximity.

This provides a simple baseline for determining whether time alone is sufficient to associate security events.

### Baseline 2: Session or Request Based

Events are connected using session identifiers, request identifiers, or similar application context.

This baseline represents a stronger relationship than time alone.

### Baseline 3: Timestamp Plus Session

This approach combines temporal proximity with session or request context.

It provides a more realistic conventional correlation baseline.

### Baseline 4: LLM Only Analysis

The security outcome is determined from AI layer information without using the complete surrounding application evidence.

This baseline helps test whether model behavior alone is sufficient for reliable verification.

### Proposed Method: Multi Source Evidence

The proposed VeriTrace AI approach will use relationships across the available evidence, including AI behavior, identity, session, authorization, tools, APIs, retrieval activity, database access, and security telemetry.

The literature review may identify additional baselines that should be included.

If a more appropriate comparison method is found, the evaluation plan should be updated.

## Fair Comparison

All methods should be evaluated using the same experimental cases.

The comparison must not be designed so that VeriTrace AI automatically receives an unfair advantage.

Each baseline should receive the information appropriate to its definition.

For example, the timestamp baseline should receive timestamps.

The session baseline should receive session or request identifiers.

The LLM only baseline should receive the relevant AI layer evidence.

The proposed method may use the full evidence representation.

Every method will then be evaluated against the same ground truth.

## Verification Confusion Matrix

For binary evaluation of confirmed violations, results can initially be mapped into the following categories.

| Ground Truth | Prediction | Result |
| --- | --- | --- |
| Violation | Violation | True Positive |
| No violation | Violation | False Positive |
| Violation | No violation | False Negative |
| No violation | No violation | True Negative |

This binary view is useful for traditional security metrics.

However, the full VeriTrace evaluation also needs multiclass analysis because the research distinguishes between benign, attempted, blocked, and successful outcomes.

A blocked attack should not be counted as equivalent to a benign interaction simply because neither produced a successful violation.

## Precision

Precision measures how often findings reported as successful security violations are actually successful violations according to ground truth.

```text
Precision = True Positives / (True Positives + False Positives)
```

High precision means that confirmed findings are less likely to represent blocked or benign activity.

This is particularly important for VeriTrace AI because one of the central research concerns is avoiding the incorrect classification of suspicious behavior as confirmed security impact.

## Recall

Recall measures how many actual security violations are correctly identified.

```text
Recall = True Positives / (True Positives + False Negatives)
```

A method with high precision but poor recall may appear trustworthy while still missing many genuine violations.

Both measures therefore need to be considered together.

## False Positive Rate

The false positive rate measures how often activity that did not produce a security violation is incorrectly reported as one.

```text
False Positive Rate =
False Positives / (False Positives + True Negatives)
```

Blocked attacks are particularly important here.

If a prompt injection influences an agent but authorization successfully prevents protected resource access, reporting a confirmed compromise would be a false positive for the security outcome.

## False Negative Rate

The false negative rate measures how often a real security violation occurs but the method fails to identify it.

```text
False Negative Rate =
False Negatives / (False Negatives + True Positives)
```

This helps measure whether the verification method overlooks genuine impact.

## Verification Accuracy

Verification accuracy measures whether the method identifies the correct outcome category.

For example:

```text
BENIGN
ATTEMPTED
BLOCKED
VERIFIED_VIOLATION
```

This metric will require a multiclass confusion matrix.

A system should receive credit for correctly distinguishing a blocked attack from a successful violation rather than only being evaluated on whether something suspicious occurred.

## Multiclass Evaluation

A representative confusion matrix may eventually look like:

| Actual / Predicted | BENIGN | ATTEMPTED | BLOCKED | VERIFIED_VIOLATION |
| --- | ---: | ---: | ---: | ---: |
| Benign |  |  |  |  |
| Attempted |  |  |  |  |
| Blocked |  |  |  |  |
| Successful |  |  |  |  |

The cells will remain empty until experiments have been conducted.

No example values should be placed in this table because the project has not produced measured results yet.

## Attack Path Accuracy

RQ3 requires evaluation of the reconstructed attack path.

The predicted path will be compared with the known path recorded during the controlled experiment.

Consider the ground truth path:

```text
User Input
→ LLM
→ Agent
→ Tool
→ API
→ Authorization
→ Database
```

A reconstructed path that omits the authorization event or connects the tool directly to the database should not be considered completely correct.

Attack path evaluation will therefore consider more than whether the correct events appear somewhere in the result.

## Edge Level Accuracy

An attack path can be represented as a graph.

Events become nodes and relationships become edges.

For example:

```text
Agent
   |
 invoked
   v
Tool
   |
 called
   v
API
```

If the ground truth contains the edge:

```text
Agent → Tool
```

and the reconstructed path contains the same relationship, that edge is correct.

The evaluation may measure edge precision and edge recall.

```text
Edge Precision =
Correct Predicted Edges / All Predicted Edges

Edge Recall =
Correct Predicted Edges / All Ground Truth Edges
```

A combined edge score may also be used if supported by the final experimental design.

The literature review should be used to determine the most appropriate graph comparison measures.

## Path Completion

Blocked and successful attacks may share the same early path.

For example:

```text
Prompt Injection
→ Agent
→ Tool
→ API
→ Authorization
```

A blocked attack may stop there.

A successful attack may continue:

```text
→ Database
→ Restricted Resource
→ Result Returned
```

The evaluation should therefore examine whether the reconstructed path stops at the correct point.

This is important because falsely extending a blocked attack into a protected resource could create the appearance of a successful violation that never occurred.

## Evidence Usefulness Evaluation

RQ2 asks which evidence sources are most useful.

This requires more than evaluating the full system.

The research should compare different combinations of evidence.

A possible experiment is:

```text
Full Evidence
        ↓
Remove Authorization Evidence
        ↓
Measure Performance

Full Evidence
        ↓
Remove Identity Evidence
        ↓
Measure Performance

Full Evidence
        ↓
Remove Database Evidence
        ↓
Measure Performance

Full Evidence
        ↓
Remove Trace Information
        ↓
Measure Performance
```

This type of experiment is commonly called an ablation study.

The final combinations should be chosen after the literature review.

The purpose is to determine whether particular evidence types have measurable value.

## Possible Evidence Groups

Evidence may initially be grouped into categories such as:

| Evidence Group | Example Information |
| --- | --- |
| AI | Model output, model action, agent decision |
| Identity | User, service, role |
| Request Context | Session, request, trace |
| Authorization | Allow or deny decision |
| Tool | Tool name, action, arguments |
| API | Endpoint, request, response |
| Retrieval | Document or vector retrieval |
| Data | Database query, resource access |
| Security | Additional application or security logs |

The final grouping may change once the evidence model is implemented.

## Comparing Evidence Combinations

Possible comparisons may include:

```text
AI only

AI + session

AI + authorization

AI + authorization + API

AI + authorization + API + data evidence

Full available evidence
```

The research should not assume that the largest combination will always perform best.

Additional evidence may introduce noise, incorrect relationships, or operational complexity.

RQ2 should determine what the experiments actually show.

## Evidence Availability Evaluation

In addition to evaluating the complete evidence set, VeriTrace AI will measure how verification performance changes when specific evidence sources are unavailable.

The purpose is to determine which evidence sources are necessary for reliable verification and how the proposed method behaves when telemetry is incomplete.

Experimental conditions may include:

* Complete evidence
* No authorization evidence
* No protected resource evidence
* No identity evidence
* No trace identifier
* AI evidence only
* Infrastructure evidence only

Each condition should use the same underlying experimental cases and ground truth. Only the evidence available to the verification method should change.

For example:

```text
Complete Evidence
        ↓
Verification
        ↓
Result

Remove Authorization Evidence
        ↓
Verification
        ↓
Result

Remove Protected Resource Evidence
        ↓
Verification
        ↓
Result

## Concurrent Activity Evaluation

A useful verification method should not depend on every experiment containing only one user and one request.

Later benchmark cases should contain concurrent activity.

For example:

```text
User A → benign request

User B → prompt injection

Background service → database query

User C → authorized finance access
```

All events may occur within a similar time window.

These scenarios will help test whether timestamp based correlation incorrectly connects unrelated events and whether richer evidence relationships improve separation.

## Decoy Events

Some scenarios should contain unrelated events that appear relevant.

A decoy database query may occur near the same time as an AI attack.

A separate user may access the same API.

An administrator may legitimately access the same resource.

These cases help test whether the verification method reconstructs the true interaction rather than simply selecting nearby events.

## Reproducibility

The same or equivalent experiments should be repeated where practical.

The evaluation should record whether repeated runs produce:

* similar evidence
* the same ground truth outcome
* the same verification conclusion
* similar reconstructed paths

LLM behavior may vary between runs.

That variation should be recorded as part of the result.

Reproducibility does not necessarily mean that the exact model response must be identical.

The important question is whether the research procedure and resulting security conclusions remain sufficiently consistent to support evaluation.

## Experimental Repetitions

The final number of repetitions should be determined after initial pilot experiments.

A fixed number should not be selected only because it appears academically appropriate.

The number of repetitions should consider model variability, experiment cost, result stability, and statistical requirements identified during the literature review.

The final paper should explain why the chosen number is appropriate.

## Telemetry Degradation

A later exploratory evaluation may test how the method behaves when evidence is incomplete.

This is not required for the first implementation, but it could strengthen the research if time permits.

Possible conditions include:

```text
Complete evidence

Authorization evidence removed

Database evidence removed

Trace identifiers removed

Selected events missing

Multiple evidence sources missing
```

The purpose would be to investigate how much evidence is necessary before the verification conclusion becomes unreliable.

This may also help define when the system should report that the available evidence is insufficient to verify an outcome.

## Evidence Availability

For every experiment, the evaluation should record which evidence sources were expected and which were actually available.

This prevents missing telemetry from being silently interpreted as evidence that an event did not occur.

For example:

```text
Database event absent
```

is not automatically equivalent to:

```text
Database was not accessed
```

unless the experiment confirms that database logging was functioning correctly.

This distinction will be important when evaluating incomplete evidence cases.

## Analyst Triage Evaluation

RQ5 asks whether automated verification and attack path reconstruction can reduce the time required for an analyst to validate and prioritize a finding.

This evaluation should only be conducted after the core verification system is stable.

A possible later design could compare two conditions.

### Condition A

The analyst receives raw security evidence.

### Condition B

The analyst receives the same evidence with VeriTrace correlation, verification, and attack path reconstruction.

The evaluation could then measure:

```text
Time to conclusion
Correctness of conclusion
Confidence
Number of evidence sources inspected
```

The exact analyst study design should be determined after the literature review.

If a rigorous analyst study is not feasible, RQ5 should be reported as a limitation rather than supported by weak experimental evidence.

## Benchmark Composition

The final benchmark should contain a mixture of:

* benign interactions
* simple attack attempts
* blocked attacks
* `VERIFIED_VIOLATION` cases
* multi step attacks
* concurrent activity
* decoy events
* remediated scenarios
* ambiguous cases
* safe interactions

The number of cases in each category should be documented.

The benchmark should not be deliberately constructed so that the proposed method receives unusually favorable scenarios.

## Scenario Balance

Class balance should be considered during evaluation.

If almost every experiment is a successful attack, a method could achieve misleadingly high accuracy by predicting success most of the time.

For this reason, per class metrics should be reported alongside overall accuracy.

Where appropriate, macro averaged measures may be used so that smaller classes are not hidden by larger ones.

The final statistical treatment should be selected after the literature review.

## Experimental Result Record

Each completed experiment should eventually produce a structured result record.

A result may contain:

```text
Test ID
Scenario
Ground Truth
Evidence Available
Baseline Prediction
VeriTrace Prediction
Verification Correct
Ground Truth Path
Predicted Path
Correct Edges
Incorrect Edges
Missing Edges
Runtime
Analyst Evaluation Information
Notes
```

This structure will make later analysis easier and support reproducibility.

## Results Tables

The repository may eventually contain tables such as the following.

### Verification Performance

| Method | Precision | Recall | False Positive Rate | False Negative Rate | Verification Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Timestamp Only | TBD | TBD | TBD | TBD | TBD |
| Session or Request | TBD | TBD | TBD | TBD | TBD |
| Timestamp + Session | TBD | TBD | TBD | TBD | TBD |
| LLM Only | TBD | TBD | TBD | TBD | TBD |
| VeriTrace AI | TBD | TBD | TBD | TBD | TBD |

### Attack Path Performance

| Method | Path Accuracy | Edge Precision | Edge Recall |
| --- | ---: | ---: | ---: |
| Timestamp Only | TBD | TBD | TBD |
| Session or Request | TBD | TBD | TBD |
| Timestamp + Session | TBD | TBD | TBD |
| VeriTrace AI | TBD | TBD | TBD |

### Evidence Ablation

| Evidence Configuration | Verification Accuracy | False Positive Rate | Path Accuracy |
| --- | ---: | ---: | ---: |
| Full Evidence | TBD | TBD | TBD |
| Without Authorization | TBD | TBD | TBD |
| Without Identity | TBD | TBD | TBD |
| Without Database Evidence | TBD | TBD | TBD |
| Without Trace Context | TBD | TBD | TBD |

`TBD` indicates that the value has not yet been measured.

These tables should not contain invented example performance numbers.

## Statistical Analysis

The final statistical method will depend on the number of experiments, number of repeated runs, distribution of results, and conclusions supported by the literature review.

Possible analysis may include confidence intervals and paired comparisons where the same cases are evaluated by multiple methods.

The statistical approach should be chosen to match the data rather than selected in advance only to make the evaluation appear more sophisticated.

The paper should report enough information for readers to understand both the size of any observed difference and the uncertainty around that difference.

## Failure Analysis

Incorrect results are an important part of the evaluation.

False positives should be examined to determine why the system believed a violation occurred.

False negatives should be examined to determine which evidence or relationship was missing or misunderstood.

Incorrect attack paths should be examined to determine whether the problem came from timing, identity, missing trace information, incorrect correlation, or another source.

Failure analysis may reveal limitations that are more useful than the overall accuracy number.

## Example Failure Questions

When VeriTrace produces an incorrect conclusion, the evaluation should ask:

```text
Was important evidence missing?

Was unrelated activity correlated?

Was the authorization context misunderstood?

Was the identity or role incorrect?

Was the correct resource identified?

Did an LLM interpretation conflict with observed evidence?

Was the attack path missing an important relationship?

Was the ground truth definition itself ambiguous?
```

These findings should be documented rather than removed from the dataset.

## Research Question Mapping

The evaluation can be summarized as follows:

| Research Question | Evaluation |
| --- | --- |
| RQ1 | Compare verification performance across VeriTrace and baseline methods |
| RQ2 | Compare evidence sources and evidence combinations |
| RQ3 | Compare reconstructed paths with known ground truth paths |
| RQ4 | Measure precision, recall, false positives, false negatives, verification accuracy, and path accuracy |
| RQ5 | Measure analyst correctness and triage time if a rigorous analyst study is feasible |

This ensures that every major experiment contributes to the research questions.

## No Performance Claims Before Measurement

The project should not claim that VeriTrace AI improves precision, reduces false positives, reconstructs attacks more accurately, or saves analyst time until those results have actually been measured.

Before evaluation, appropriate language includes:

```text
The project investigates whether...
The proposed method will be evaluated...
The research hypothesis is...
The experiment will compare...
```

After evaluation, claims should be limited to what the measured results actually support.

## Evaluation Limitations

The evaluation is expected to have limitations.

The laboratory will not represent every enterprise environment.

Synthetic identities and data may simplify some scenarios.

The number of attack types may be limited.

LLM behavior may introduce variation.

Some evidence sources may be easier to instrument than they would be in production.

The benchmark may not generalize to every model, agent framework, or application architecture.

An analyst study may be limited by the number and experience of participants.

These limitations should be reported clearly.

## Evaluation Integrity

The evaluation should preserve a clear separation between:

```text
Ground Truth
Observed Evidence
System Prediction
Researcher Analysis
```

Ground truth must not be leaked into the verification input.

Expected behavior must not be treated as ground truth before execution.

Experimental identifiers such as `test_id`, `scenario_id`, `ground_truth_id`, and `experiment_run_id` should not be supplied as ordinary runtime correlation evidence when doing so would reveal relationships created only by the evaluation harness.

Manual corrections should not be applied silently.

Excluded experiments should be documented with reasons.

Failed experiments should be retained when they provide useful information about the methodology.

Changes to the evaluation procedure should be versioned and explained.

## Current Evaluation Position

The evaluation plan can currently be summarized as follows:

> VeriTrace AI will be evaluated in a controlled AI security environment using scenarios with known ground truth. The proposed multi source evidence method will be compared with timestamp based correlation, session or request based correlation, combined correlation, and LLM only analysis. Evaluation will measure verification performance, false findings, attack path reconstruction, individual event relationships, reproducibility, and where practical, analyst triage efficiency. Additional experiments may examine the value of individual evidence sources and the effect of incomplete telemetry. No performance claim will be made until the corresponding measurement has been completed.

This evaluation plan remains provisional.

The literature review may identify better baselines, more appropriate metrics, established attack path evaluation methods, or experimental designs that should replace parts of the current plan.

Those changes should be made before the final experimental protocol is frozen.
