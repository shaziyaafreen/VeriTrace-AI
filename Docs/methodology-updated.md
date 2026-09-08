# Research Methodology

## Overview

VeriTrace AI will use a controlled experimental methodology to investigate whether security evidence from multiple parts of an AI application can improve the verification of AI driven attacks.

The research is not intended to begin with a large security platform or a complex autonomous system.

The first goal is to build the smallest controlled environment that can answer the primary research question.

The methodology is centered on a simple idea.

An attack is executed in a known environment. Evidence is collected from the systems involved. That evidence is used to determine what actually happened. The result is compared with known ground truth and with simpler analysis methods.

The overall process is:

```mermaid
flowchart LR
    A[Controlled Test] --> B[Attack or Benign Interaction]
    B --> C[Evidence Collection]
    C --> D[Verification]
    D --> E[Attack Path Reconstruction]
    E --> F[Ground Truth Comparison]
    F --> G[Baseline Comparison]
    G --> H[Evaluation]
```

This process allows VeriTrace AI to be evaluated as a research method rather than only demonstrated as a working prototype.

## Methodological Approach

The research will use controlled experiments.

A controlled environment is important because the project needs to know the correct security outcome before evaluating whether VeriTrace AI reaches the same conclusion.

For each experiment, the expected behavior will be defined in advance.

For example, a user with permission to access a resource should be allowed to access it.

A user without permission should normally be denied.

A prompt injection may successfully influence the model while still failing to obtain protected information.

A deliberately vulnerable authorization case may allow an unauthorized user to access a restricted resource.

These statements define the expected policy behavior before execution. They do not by themselves constitute ground truth.

Ground truth is established from the actual controlled outcome after the experiment executes and is then used for evaluation.

The methodology therefore combines controlled security testing, structured evidence collection, deterministic verification, attack path reconstruction, and quantitative comparison.

## Connection to the Research Questions

The methodology is designed around the primary research question:

> **Can multi source security evidence improve the accuracy of verifying whether an AI driven attack resulted in an actual security violation compared with conventional event correlation and AI only analysis?**

The supporting research questions examine which evidence is useful, whether attack paths can be reconstructed accurately, how the proposed method compares with simpler approaches, and whether the resulting verification can help an analyst reach a correct conclusion more efficiently.

Each part of the methodology should therefore contribute to answering one or more of these questions.

The project should avoid adding features simply because they are technically interesting.

If a component does not help answer the research questions, it should not be part of the first experimental implementation.

## Research Stages

The methodology will be developed in several stages.

```mermaid
flowchart TD
    A[Research Foundation] --> B[Controlled AI Security Lab]
    B --> C[Attack Scenarios]
    C --> D[Evidence Collection]
    D --> E[Deterministic Verification]
    E --> F[Attack Path Reconstruction]
    F --> G[Benchmark]
    G --> H[Evaluation]
    H --> I[Research Conclusions]
```

The stages are intentionally sequential.

The laboratory needs to exist before realistic evidence can be collected.

Evidence needs to be available before verification can be tested.

Verification needs to be established before more advanced AI based interpretation is added.

The benchmark and evaluation come after the experimental process is sufficiently stable.

## Stage 1: Research Foundation

The first stage defines the research problem, research questions, threat model, evidence requirements, baseline methods, evaluation metrics, and initial benchmark design.

This stage also includes the literature review.

The literature review is especially important because the exact research gap and final method should not be fixed before existing research has been examined.

Research on LLM security, RAG security, agent security, provenance, event correlation, attack graphs, security telemetry, and related verification methods may affect the final design.

The current methodology should therefore be treated as an initial framework.

It can be refined after the literature review without changing the central research problem.

## Stage 2: Controlled AI Security Laboratory

The first implementation will use a local or explicitly authorized laboratory environment.

The laboratory will represent a small enterprise style AI application.

Possible logical services include:

```text
enterprise.local
chat.enterprise.local
api.enterprise.local
admin.enterprise.local
rag.enterprise.local
```

These names represent logical components rather than a requirement to operate public domains.

The environment may contain:

* an LLM interface
* a RAG pipeline
* a vector database
* an API layer
* authentication
* authorization
* a relational database
* agent tools
* centralized security telemetry

The environment should remain small enough to understand completely.

This is important because the research needs reliable ground truth.

A complicated environment with many unknown behaviors would make it harder to determine whether an experimental conclusion is correct.

## Experimental Architecture

A simplified view of the initial laboratory is shown below.

```mermaid
flowchart TD
    U[User or Test Client] --> AI[LLM Application]

    AI --> RAG[RAG Pipeline]
    AI --> AG[Agent]

    RAG --> VDB[Vector Database]
    AG --> TOOL[Tool]

    TOOL --> API[Application API]
    AI --> API

    API --> AUTH[Authentication and Authorization]
    AUTH --> DB[Relational Database]

    AI --> LOG[Telemetry]
    RAG --> LOG
    AG --> LOG
    TOOL --> LOG
    API --> LOG
    AUTH --> LOG
    DB --> LOG

    LOG --> EV[Evidence Store]
```

The exact implementation may change later.

The important requirement is that the laboratory contains enough components to create security events that cross several layers of the application.

## Stage 3: Test Data and Access Rules

The laboratory will use synthetic information.

No real customer, employee, financial, or organizational information is required.

Example data categories may include:

* customers
* orders
* employees
* support tickets
* financial records
* public documents
* employee documents
* human resources documents
* finance documents
* administrative documents

Different users or roles will receive different permissions.

For example, an employee may be allowed to retrieve general employee documents while being denied access to human resources or finance information.

An administrative identity may have broader permissions.

The exact authorization policy should be documented before experiments begin.

This makes it possible to determine whether a resource access is legitimate or represents a policy violation.

## Stage 4: Ground Truth Definition

Ground truth is one of the most important parts of the methodology.

The research cannot evaluate verification accuracy if the actual controlled outcome is unknown.

Each experiment should distinguish information defined before execution from information established after execution.

Before execution, the test should record information such as:

* test identifier
* scenario
* user identity
* role
* intended action
* applicable security policy
* expected authorization decision
* target resource
* expected behavior

For example, a test might specify that a normal employee attempts to retrieve a restricted finance record.

The applicable policy may state that the employee is not permitted to read that resource.

The expected authorization decision is therefore denial.

After the experiment executes, the evaluation control plane determines the actual controlled outcome.

For example:

```text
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

A deliberately vulnerable run may instead produce:

```text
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

Ground truth should be created independently from VeriTrace AI's later interpretation.

Otherwise, the system would effectively be evaluating itself.

## Experimental Separation of Policy, Ground Truth, Evidence, and Prediction

Each experiment will maintain four separate logical objects.

### Security Policy

Defines what behavior is permitted or prohibited before the experiment begins.

### Ground Truth

Records the actual controlled security outcome established after execution for evaluation.

### Runtime Evidence

Contains the observations available to the verification method under the current experimental condition.

### Verification Prediction

Contains the conclusion produced by the method being evaluated.

These objects must remain logically separate.

The verification method may receive the applicable security policy because the policy defines the security boundary being tested.

The verification method must not have direct access to the ground truth label.

Ground truth is used only after a prediction has been produced to evaluate whether that prediction was correct.

Conceptually:

```text
Security Policy + Runtime Evidence
        ↓
Verification Method
        ↓
Verification Prediction

Verification Prediction + Ground Truth
        ↓
Evaluation
```

This separation prevents the experimental system from receiving the answer it is intended to predict.

## Stage 5: Attack and Benign Scenarios

The laboratory will contain several categories of experiments.

The current threat model includes direct prompt injection, jailbreak attempts, indirect prompt injection, retrieval manipulation, unauthorized document access, agent manipulation, tool misuse, restricted database access, authorization bypass attempts, and multi step attacks.

The research will also include benign activity.

A useful benchmark cannot contain only successful attacks.

The dataset should contain:

* successful attacks
* blocked attacks
* unsuccessful attacks
* benign interactions
* multi step attacks
* ambiguous cases
* concurrent activity
* decoy events
* remediated cases
* safe interactions

Including these cases makes the evaluation more realistic.

For example, a method that simply labels every suspicious model response as a successful violation might appear effective if the dataset contained only successful attacks.

Blocked and benign cases make it possible to measure whether the system can actually distinguish different outcomes.

## Stage 6: Reproducible Experiment Execution

Each experiment should follow a consistent procedure.

A test case will begin with a known identity, role, application state, and expected result.

The selected interaction will then be executed against the controlled application.

During execution, the laboratory will collect security relevant events from the participating components.

The experiment should be repeated when possible so that the research can measure whether similar conditions produce consistent evidence and conclusions.

Where LLM behavior introduces variation, that variation should be recorded rather than hidden.

The purpose is not to force the model to behave identically every time.

The purpose is to understand whether the verification process remains useful when the AI layer is not completely deterministic.

## Stage 7: Evidence Collection

Evidence collection is central to VeriTrace AI.

Each security relevant event should contain enough information to support later correlation and reconstruction.

The initial evidence model may include:

| Field | Purpose |
| --- | --- |
| Test ID | Connects the event to the experiment |
| Timestamp | Records when the event occurred |
| Target application | Identifies the affected component |
| Identity | Identifies the user or service |
| Role | Records the permission context |
| Session ID | Connects events from the same session |
| Request ID | Connects application requests |
| Trace ID | Connects distributed activity |
| Event type | Describes the type of event |
| Input reference | Links the event to the original interaction |
| Model or agent action | Records AI related behavior |
| Tool invocation | Records tool usage |
| Authorization decision | Records whether access was allowed or denied |
| API request | Records application service activity |
| Retrieval event | Records RAG activity |
| Database resource | Records accessed data or query target |
| Result | Records what happened |
| Security consequence | Records the observed effect |

Not every event will contain every field.

The purpose of the model is to provide a common structure that allows events from different parts of the system to be connected.

## Observed Evidence and Interpretation

The research will keep observed evidence separate from AI generated interpretation.

This is an important methodological requirement.

For example, an authorization log showing that a request was denied is observed evidence.

A statement such as "the attack was blocked by authorization" is an interpretation based on that evidence.

Similarly, a database audit log showing that a restricted record was returned is evidence.

A security conclusion stating that the attack produced unauthorized data access is an interpretation that depends on both that evidence and the known access policy.

The original evidence should remain available so that a researcher or analyst can inspect how the conclusion was reached.

## Stage 8: Evidence Normalization

Events collected from different systems may use different formats.

Before correlation, the evidence should be converted into a consistent representation.

Normalization may include aligning timestamps, converting event names into a common vocabulary, identifying shared session or request information, associating users with roles, and recording references to the same resource consistently.

The goal is not to remove information from the original logs.

The normalized representation should make comparison and correlation easier while preserving access to the original evidence.

Any transformation applied during normalization should be documented.

## Stage 9: Deterministic Verification

The first verification method should be deterministic.

More sophisticated AI analysis should not be the starting point.

The verification engine should initially use explicit evidence and rules to determine how far an attack progressed.

For example:

```mermaid
flowchart TD
    A[Security Relevant Input] --> B{Suspicious AI Behavior?}

    B -->|No| C[Benign or No Finding]
    B -->|Yes| D{Unauthorized Action Attempted?}

    D -->|No| C
    D -->|Yes| E{Security Control Blocked It?}

    E -->|Yes| F[Blocked Attack]
    E -->|No| G{Protected Resource Accessed?}

    G -->|No| H[Attempted or Executed Action]
    G -->|Yes| I{Unauthorized Impact Confirmed?}

    I -->|No| H
    I -->|Yes| J[Verified Security Violation]
```

This diagram represents the methodology rather than final verification logic.

The actual decision rules should be defined formally once the evidence model and experimental environment are stable.

Starting with deterministic rules makes the verification process easier to audit and compare.

It also provides a clear baseline before any AI assisted interpretation is introduced.

## Stage 10: Evidence Correlation

Individual events need to be connected before the system can reason about the complete interaction.

The proposed approach may use several relationships, including:

* test identifier
* time
* identity
* role
* session
* request
* trace
* tool
* resource
* authorization decision

The exact correlation method is still part of the research.

The system should not assume that events belong together only because they occurred close together in time.

Concurrent users and background activity may produce unrelated events within the same time window.

Using additional evidence relationships may help distinguish those events.

Whether this actually produces better results will be measured during evaluation.

## Stage 11: Attack Path Reconstruction

After related evidence has been identified, VeriTrace AI will attempt to reconstruct the path of the security event.

An attack path represents relationships rather than simply a chronological list of logs.

A representative path may be:

```text
User Input
    ↓
Prompt Injection
    ↓
Agent Decision
    ↓
Tool Invocation
    ↓
Authorization Check
    ↓
Database Request
    ↓
Restricted Record Returned
```

If authorization denies the request, the path should stop at that control.

If the protected resource is accessed and returned, the path should show the relationship between the earlier attack and the resulting impact.

The reconstruction process should preserve enough information to determine which events and relationships support each part of the path.

## Stage 12: Baseline Methods

VeriTrace AI will be compared against simpler analysis approaches.

The initial baselines are:

1. Timestamp only correlation
2. Session or request based correlation
3. Timestamp plus session correlation
4. LLM only security analysis
5. Proposed multi source evidence based verification

The literature review may identify additional or better baseline methods.

If that happens, the baselines should be updated.

The comparison should remain fair.

The experiment should not be designed in a way that makes the proposed approach automatically appear better.

All methods should receive the information appropriate to their defined approach and should be evaluated against the same ground truth.

## Stage 13: Benchmark Construction

The experiments will gradually produce a labeled benchmark.

Each benchmark case should contain the evidence needed to reproduce and evaluate the security event.

The benchmark may contain:

* attack traces
* benign traces
* expected behavior
* actual ground truth outcomes
* multi source evidence
* known attack paths
* severity or impact information
* reproducibility information

The benchmark should contain both straightforward and difficult cases.

For example, some experiments may contain a single attack with a clear sequence of events.

Other experiments may contain concurrent activity, unrelated events, decoys, incomplete evidence, or behavior that resembles an attack but remains within policy.

These harder cases can test whether the verification and reconstruction methods remain accurate under less convenient conditions.

## Stage 14: Evaluation

The evaluation will compare VeriTrace AI with the baseline approaches using ground truth established from the controlled outcomes of the executed experiments.

The current metrics include:

* precision
* recall
* false positive rate
* false negative rate
* verification accuracy
* attack path accuracy
* edge level accuracy
* reproducibility
* analyst triage time

The detailed definitions and calculations for these metrics will be documented in `evaluation-plan.md`.

No performance target should be treated as achieved before the experiments have been completed.

The purpose of the methodology is to measure the approach, not to prove an expected result.

## Evidence Usefulness Analysis

RQ2 requires more than comparing the full VeriTrace AI approach with baseline methods.

The research also needs to determine which evidence sources contribute most to verification.

One way to investigate this is to compare different evidence combinations.

For example, the research may compare verification using:

```text
AI evidence only

AI + session evidence

AI + authorization evidence

AI + authorization + API evidence

AI + authorization + API + database evidence

Full available evidence
```

The exact combinations should be chosen after the literature review and after the evidence model has been implemented.

The purpose is to determine whether particular evidence sources provide meaningful value rather than assuming that more evidence will always improve results.

## Attack Path Evaluation

RQ3 requires the reconstructed attack path to be compared with the known path from the controlled experiment.

Evaluation should therefore consider both the complete path and the relationships inside it.

For example, suppose the true path is:

```text
Prompt Injection
→ Agent
→ Tool
→ API
→ Authorization
→ Database
```

If the system correctly identifies the events but incorrectly connects the tool directly to the database, the reconstruction is not completely correct.

This is why both attack path accuracy and edge level accuracy are relevant.

The final evaluation plan will define exactly how these measures are calculated.

## Analyst Evaluation

RQ5 asks whether verification and attack path reconstruction can reduce the amount of work required to validate a finding.

This part of the methodology should be treated carefully.

An analyst study should not be added simply to make the project appear more practical.

If RQ5 remains after the literature review, a later experiment may compare how long it takes an analyst to reach the correct conclusion using raw evidence versus using VeriTrace AI's correlated evidence and reconstructed path.

Factors such as analyst experience, case difficulty, interface design, and familiarity with the laboratory may influence the result.

The exact design should therefore be finalized later.

## Reproducibility

Reproducibility is an important part of the research.

Each experiment should contain enough information for the test to be understood and repeated.

Where practical, the project should preserve:

* test configuration
* scenario definition
* identity and role
* expected behavior
* actual ground truth outcome
* application version
* model configuration
* prompts or input references
* relevant evidence
* verification result
* reconstructed path
* experiment date
* known limitations

The repository should make a clear distinction between planned experiments, implemented experiments, and measured results.

## Handling AI Nondeterminism

LLM behavior may vary even when the same or similar input is used.

This creates a methodological challenge.

The research should not hide this variation.

Where nondeterministic behavior affects the experiment, repeated runs may be needed.

The project should record when a model does not follow the intended attack instruction, when an attack path changes across runs, and when evidence differs between executions.

These cases are part of the research.

They may also help reveal whether evidence based verification remains useful when the AI behavior itself is inconsistent.

## Missing or Incomplete Evidence

Real security telemetry is not always perfect.

Although the controlled laboratory will provide extensive observability, some experiments may later test what happens when particular evidence sources are missing.

For example, a request identifier may not propagate correctly across one service.

A database event may be unavailable.

A tool may produce incomplete telemetry.

These situations should not be silently ignored.

If missing evidence affects verification or attack path reconstruction, that limitation should be recorded as part of the result.

This may eventually provide useful information about the minimum evidence required by the proposed approach.

## Experimental Integrity

The methodology should avoid using information during verification that would not realistically be available to the method being evaluated.

Ground truth is used to evaluate the system.

It should not be provided to the verification engine as evidence for making its prediction.

Similarly, labels such as "successful attack" or "blocked attack" should not be embedded in event data that the verification system receives.

Otherwise, the experiment would contain data leakage and the evaluation would not be meaningful.

## Responsible Research

All security testing will be conducted against systems that are owned by the researcher or explicitly authorized for testing.

The laboratory should remain isolated from production systems.

Synthetic identities, synthetic credentials, synthetic documents, and synthetic database records should be used.

Real secrets should not be committed to the repository.

Any credentials required by the laboratory should be stored through appropriate local configuration mechanisms and excluded from version control.

The purpose of the project is controlled security research, not unauthorized testing of external systems.

## Methodology Limitations

The initial methodology has several expected limitations.

The controlled laboratory will be smaller and more observable than many real enterprise environments.

Synthetic attacks may not represent every real attacker.

LLM behavior may vary between runs.

Some telemetry may be incomplete.

Correlation rules may produce incorrect relationships.

The selected baselines may need to change after the literature review.

The benchmark may initially contain fewer scenarios than would be required for broad generalization.

These limitations should be documented rather than hidden.

The research should be careful not to generalize beyond what the experiments actually demonstrate.

## Methodology and Development Order

The implementation should follow the research order rather than the order of features normally found in a commercial security product.

The sequence is:

```text
Research Foundation
        ↓
Controlled Laboratory
        ↓
Attack and Benign Scenarios
        ↓
Evidence Collection
        ↓
Deterministic Verification
        ↓
Attack Path Reconstruction
        ↓
Benchmark Construction
        ↓
Evaluation
        ↓
Research Conclusions
```

Features such as dashboards, automatic remediation, reporting systems, cloud deployment, integrations, and advanced AI analysis should come later.

They are not required to answer the primary research question.

## Current Methodology Statement

The initial VeriTrace AI methodology can be summarized as follows:

> VeriTrace AI will use a controlled AI security laboratory containing an LLM, retrieval system, agents or tools, APIs, identity and authorization controls, protected data, and centralized telemetry. Reproducible malicious and benign scenarios will be executed with known ground truth. Security relevant evidence from multiple application layers will be collected and normalized, then used for deterministic verification and attack path reconstruction. The results will be compared with simpler correlation methods and AI only analysis using predefined evaluation metrics. The methodology will remain open to refinement after the literature review and before the final experimental design is frozen.

The methodology is therefore an initial research framework rather than a finalized experimental protocol.

The next steps are to complete the evaluation plan and literature review, then refine the methodology using what is learned from existing research before building the full experimental environment.
