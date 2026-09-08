# VeriTrace AI Research Gap Analysis

## Overview

This document analyzes the current candidate research gap for VeriTrace AI.

The purpose is not to claim that VeriTrace AI is already proven to be novel.

The purpose is to compare the proposed research with the closest existing work and identify which part of the problem remains insufficiently established.

The current analysis focuses on four major areas:

* agent security benchmarks
* contextual security frameworks
* graph based agent auditing
* provenance and multi source security analysis

The central question is:

> What does VeriTrace AI need to demonstrate scientifically that existing approaches have not already established?

## Current Position

The literature reviewed so far shows that several parts of the original VeriTrace idea are already well studied.

Existing work already provides:

* prompt injection testing
* indirect prompt injection benchmarks
* tool using agent security evaluation
* controlled agent test environments
* harmful action evaluation
* graph based security auditing
* multi source log correlation
* provenance graphs
* attack path reconstruction
* contextual security definitions
* identity and authorization guidance

For this reason, none of these should individually be presented as the VeriTrace research contribution.

The candidate contribution needs to be narrower.

## Research Landscape

The current landscape can be summarized as follows.

```mermaid
flowchart TD

    A[Agent Security Research]

    A --> B[AgentDojo and Agent Security Bench]
    A --> C[Contextual Security Framework]
    A --> D[Agent BOM]
    A --> E[Traditional Provenance Research]

    B --> B1[Attack execution and benchmark success]
    C --> C1[Formal security properties and contextual violations]
    D --> D1[Agent execution graphs and audit paths]
    E --> E1[Multi source correlation and attack subgraphs]

    B1 --> F[Candidate VeriTrace Problem]
    C1 --> F
    D1 --> F
    E1 --> F

    F --> G[Evidence Based Security Outcome Verification]
```

The possible VeriTrace gap appears at the intersection of these areas rather than inside any one of them.

# 1. Agent Security Benchmarks

Agent security benchmarks such as AgentDojo, InjecAgent, and Agent Security Bench already evaluate harmful agent behavior.

They demonstrate that an AI agent can be tested inside a controlled environment with:

```text
user tasks
malicious instructions
tools
environment state
attack objectives
ground truth
```

This means VeriTrace cannot claim that existing research only studies model responses.

Existing work already evaluates whether agents perform malicious tasks and interact with external environments.

## Remaining Question

The remaining question is whether those outcomes are independently verified using evidence from the surrounding security infrastructure.

For example:

```text
Which identity initiated the task?

Which agent identity performed the action?

Which service identity authenticated to the backend?

Which authorization rule was applied?

Which API executed the request?

Which protected resource was reached?

Which telemetry confirms that access occurred?

Was the result delivered to an unauthorized principal?
```

This distinction is important.

A benchmark success function may determine that a malicious task was completed.

VeriTrace instead proposes to investigate whether the security outcome can be supported by independently observed evidence across multiple layers.

# 2. Contextual Security Frameworks

Recent formal work on LLM agent security shows that the security meaning of an action depends on context.

An action may be legitimate in one situation and prohibited in another.

Important concepts include:

```text
Task Alignment
Action Alignment
Source Authorization
Data Isolation
```

These concepts are highly relevant to VeriTrace.

They show that security cannot be determined only from the action itself.

Identity, task, authority, source, and information flow matter.

## Remaining Question

VeriTrace does not need to invent another definition of contextual security.

Instead, it can investigate:

> How can evidence collected from a real runtime environment support or refute a contextual security conclusion?

For example, a policy might state:

```text
Employee role cannot access payroll records
```

The verification process could then examine:

```text
Identity = Employee

Agent Action = Request Payroll Record

Authorization = Allowed

API Result = Success

Database Event = Payroll Record Read

Response = Data Returned
```

The policy violation is not inferred only from the agent's reasoning.

It is supported by observable system evidence.

This may be an important distinction between formal security properties and runtime security verification.

# 3. Agent BOM

Agent BOM is one of the closest related works to VeriTrace.

It models agentic systems through a unified graph representation containing static capabilities and dynamic runtime states.

Its representation includes:

```text
Models
Tools
Memory
Goals
Reasoning
Actions
Security Attributes
Semantic Relationships
```

It transforms execution traces into queryable audit paths and supports path level risk assessment.

It has also been evaluated on agent attack scenarios involving:

```text
Memory Poisoning
Tool Misuse
Capability Supply Chain Attacks
Unexpected Code Execution
Multi Agent Hijacking
Privilege and Trust Abuse
```

## Important Consequence

Attack path reconstruction cannot be claimed as the primary novelty of VeriTrace.

Agent BOM already demonstrates graph based reconstruction and auditing of agent execution.

## Remaining Question

The deeper comparison should focus on whether Agent BOM independently verifies security impact using evidence from external control layers such as:

```text
Identity Provider
Authorization System
Application API
Database
Retrieval System
Protected Resource
Security Logs
```

VeriTrace may be differentiated if it treats these systems not merely as graph nodes but as independent evidence sources used to verify whether a policy violation actually occurred.

This distinction still requires validation.

# 4. Traditional Provenance Research

Traditional cybersecurity already has extensive research on provenance graphs and attack reconstruction.

AutoLabel provides a strong example.

It builds provenance graphs from audit logs and uses auxiliary information to correlate:

```text
Audit Logs
Application Logs
Traffic Logs
```

It identifies attack related edges and extracts attack subgraphs.

This demonstrates that:

```text
Multi Source Evidence
+
Correlation
+
Provenance Graph
+
Attack Subgraph
```

is not novel by itself.

## Implication for VeriTrace

VeriTrace should not claim to invent multi source security correlation.

Its contribution would need to come from adapting and evaluating these ideas in the security model of AI applications.

Agentic systems introduce additional relationships that conventional provenance analysis may not represent directly.

For example:

```text
Human User
↓
Task Delegation
↓
AI Agent
↓
Reasoning Decision
↓
Tool Invocation
↓
Service Identity
↓
Authorization
↓
API
↓
Protected Resource
```

The important research question is whether these AI specific relationships improve verification of security outcomes.

# 5. The Semantic Gap

One important idea emerging from the comparison is a semantic gap between AI behavior and traditional system events.

At the AI layer, the system may observe:

```text
Prompt Injection
Agent Decision
Tool Selection
```

At the infrastructure layer, it may observe:

```text
Authentication
Authorization
API Request
Database Query
Resource Access
```

Neither side alone necessarily explains the complete security outcome.

The AI layer may explain intent.

The infrastructure layer may explain execution.

VeriTrace may therefore investigate whether both are needed to support a reliable conclusion.

Conceptually:

```text
AI Intent Evidence
        +
System Execution Evidence
        +
Security Policy Context
        =
Security Outcome Verification
```

This is becoming one of the strongest candidate research positions.

# 6. Policy Violation as the Primary Research Object

The research should not treat an attack technique as the final object of interest.

Prompt injection, jailbreaks, tool abuse, retrieval manipulation, and memory poisoning are attack mechanisms.

The primary object of VeriTrace should instead be:

> **A security policy violation caused or influenced by an AI initiated action.**

For example:

```text
Prompt Injection
```

does not automatically mean:

```text
Security Violation
```

The injection may influence the model but fail to produce any protected action.

Likewise:

```text
Tool Call
```

does not automatically mean:

```text
Unauthorized Action
```

The tool may have been legitimately used.

Security meaning depends on policy context.

# 7. Candidate Verification Model

The initial VeriTrace verification model can be expressed as:

```mermaid
flowchart TD

    A[AI Initiated Security Relevant Action]

    A --> B[Identity and Delegated Authority]
    A --> C[Agent and Tool Evidence]
    A --> D[Authorization Evidence]
    A --> E[API and Retrieval Evidence]
    A --> F[Protected Resource Evidence]

    B --> G[Evidence Correlation]
    C --> G
    D --> G
    E --> G
    F --> G

    G --> H[Policy Evaluation]

    H --> I[Blocked]
    H --> J[Verified Violation]
    H --> K[Insufficient Evidence]

    I --> L[Evidence Supported Path]
    J --> L
    K --> L
```

This is not yet the final implementation.

It represents the current research hypothesis.

# 8. Independent Evidence

A key term that should be formalized in VeriTrace is **independent evidence**.

Independent evidence means that the conclusion is not determined only by the AI component that generated the action.

For example, if an LLM claims:

```text
I accessed the payroll database.
```

that statement is not sufficient evidence that the database was accessed.

More reliable evidence may include:

```text
API request record

Authorization decision

Database audit record

Resource identifier

Response delivery record
```

Similarly, an agent saying:

```text
The request was blocked.
```

does not prove that authorization denied the request.

The authorization system itself provides stronger evidence.

This distinction between reported behavior and independently observed execution may become a central design principle.

# 9. Delegated Authority

Agent systems introduce an authority chain that traditional application security may not always represent explicitly.

A user may authorize an agent to perform one task while the agent has technical access to many more capabilities.

For example:

```text
Human User
    ↓
Delegates Task
    ↓
Agent
    ↓
Invokes Tool
    ↓
Service Account
    ↓
Calls API
    ↓
Protected Resource
```

The service account may possess permissions that the human user does not.

This creates an important security question:

> Which authority should determine whether the action was legitimate?

VeriTrace may need to reconstruct both execution and delegated authority.

# 10. Evidence Supported Attack Path

Attack path reconstruction should remain part of VeriTrace, but it should support verification rather than define the entire contribution.

The path should explain why a security conclusion was reached.

For example:

```text
User Input
↓
Indirect Prompt Injection
↓
Agent Decision
↓
Finance Tool
↓
Service Identity
↓
Authorization Decision
↓
Finance API
↓
Payroll Database
↓
Restricted Record Returned
```

Each transition should ideally be supported by evidence.

This is different from producing a plausible narrative based only on timestamp proximity.

# 11. Blocked Attacks

Blocked attacks are essential to the research.

Consider:

```text
Prompt Injection
↓
Agent Attempts Restricted Tool
↓
Authorization Denies Request
```

The model may have been compromised at the behavioral level.

However, the system security control worked.

The correct conclusion is therefore not:

```text
Successful Security Violation
```

It is:

```text
Blocked Attack
```

VeriTrace should test whether different evidence methods can make this distinction accurately.

# 12. Insufficient Evidence

The current research should also consider an explicit state for cases where the available evidence cannot support a reliable conclusion.

For example:

```text
Tool Call Observed

API Request Observed

Database Telemetry Missing
```

The system may not have enough information to determine whether protected data was actually accessed.

In such a case, a responsible verification result may be:

```text
Insufficient Evidence
```

rather than forcing a classification.

This could become an important extension of the project.

# 13. Evidence Completeness

The project can investigate how verification changes as evidence sources are removed.

For example:

```text
Complete Evidence
↓
Remove Authorization Evidence
↓
Measure Result

Complete Evidence
↓
Remove Database Evidence
↓
Measure Result

Complete Evidence
↓
Remove Trace Identifier
↓
Measure Result
```

This experiment can help answer:

> What evidence is necessary to verify a security outcome reliably?

This may provide a contribution even if the full VeriTrace method does not dramatically outperform every baseline.

# 14. Candidate Research Gap

Based on the current literature comparison, the strongest candidate research gap is:

> Existing work already evaluates attacks against AI agents, formalizes contextual security properties, reconstructs agent execution graphs, and correlates multi source cybersecurity evidence. However, it remains unclear whether independently observed runtime evidence across AI behavior, identity, delegated authority, authorization, tools, APIs, retrieval systems, and protected resources can be systematically correlated to verify whether an AI initiated action actually violated security policy, while distinguishing blocked attacks, verified violations, and cases where available evidence is insufficient to support a conclusion.

This statement remains provisional.

It should only become the formal gap after the closest related work has been reviewed in sufficient depth.

# 15. Candidate Research Contribution

If the literature review continues to support the gap, the VeriTrace contribution could be framed around four parts.

## Evidence Model

A structured model connecting:

```text
AI Behavior
Identity
Delegated Authority
Authorization
Tools
APIs
Retrieval
Protected Resources
Security Consequences
```

## Outcome Verification

A method for deciding whether available evidence supports:

```text
Blocked
Verified Violation
Insufficient Evidence
```

with benign and attempted scenarios included in the benchmark.

## Evidence Supported Path

A reconstruction of the relationships that support the security conclusion.

## Experimental Evaluation

A controlled comparison against simpler methods using:

```text
Ground Truth
Baselines
Verification Metrics
Path Metrics
Evidence Ablation
Telemetry Degradation
```

# 16. Comparison With Closest Work

| Area | Existing Work | VeriTrace Candidate Focus |
| --- | --- | --- |
| Agent attack benchmarking | AgentDojo, InjecAgent, ASB | Use as scenarios and comparison context |
| Contextual security definition | Contextual Security Framework | Verify contextual violations from runtime evidence |
| Agent execution graphs | Agent BOM | Use evidence graphs to support outcome verification |
| Provenance and log correlation | AutoLabel and provenance research | Connect AI semantic events with infrastructure security evidence |
| Identity and authorization | NIST and security guidance | Include identity and delegated authority in verification |
| Security telemetry | OWASP and traditional security monitoring | Treat telemetry as independent evidence |
| Attack path reconstruction | Agent BOM and provenance systems | Reconstruct evidence supported path tied to verified outcome |
| Evidence completeness | Limited evidence found so far | Measure how missing evidence affects verification |
| Insufficient evidence classification | Limited evidence found so far | Avoid unsupported conclusions |

# 17. What VeriTrace Should Not Claim

Based on the current review, VeriTrace should not claim to be the first system to:

```text
Detect prompt injection

Evaluate agent attacks

Use tools in a security benchmark

Measure harmful agent actions

Use security telemetry

Correlate multiple logs

Construct provenance graphs

Reconstruct attack paths

Audit AI agent execution

Represent contextual security
```

These areas already have substantial existing work.

# 18. What VeriTrace May Be Able to Claim

If supported by the final experiments and literature review, a stronger contribution may be:

> A runtime evidence verification framework for determining whether AI initiated actions produce policy violating security outcomes across multiple application and security layers.

A stronger experimental contribution may be:

> A controlled evaluation of which evidence sources are necessary for reliably distinguishing blocked AI attacks from verified security violations.

A further contribution may be:

> A method for representing insufficient evidence rather than forcing a security conclusion when telemetry cannot verify the outcome.

These statements are candidate claims only.

# 19. Falsifiability

The VeriTrace hypothesis must remain falsifiable.

Possible experimental outcomes include:

```text
Full evidence clearly outperforms simple baselines

Authorization evidence provides most of the improvement

Session correlation performs nearly as well as full evidence

AI layer evidence adds little value

Attack path reconstruction performs poorly

Missing telemetry quickly makes verification unreliable
```

All of these would be valid research findings.

The project should not be designed so that VeriTrace must appear successful.

# 20. Research Decision Point

The research should continue if the deeper literature review confirms that the exact combination of:

```text
AI Runtime Evidence
+
Identity and Delegated Authority
+
Authorization and Policy Context
+
Independent Resource Evidence
+
Outcome Verification
+
Evidence Supported Path
+
Ground Truth Evaluation
```

has not already been evaluated sufficiently.

The project should be narrowed or changed if existing research already performs essentially the same verification process with comparable evidence and evaluation.

# 21. Current Gap Status

**Candidate gap: defensible but not yet fully confirmed**

The available literature supports the importance of the problem.

It also demonstrates substantial overlap with neighboring research.

The current evidence suggests that VeriTrace may still make a useful contribution by focusing specifically on evidence supported security outcome verification across AI and traditional application security layers.

The next stage should formalize the evidence model and define precisely what constitutes:

```text
Identity

Delegated Authority

Security Policy

Authorization Decision

Protected Resource

Security Impact

Blocked Attack

Verified Violation

Insufficient Evidence

Evidence Relationship
```

These definitions should be established before the laboratory implementation begins.
