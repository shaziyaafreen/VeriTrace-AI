# Research Questions

## Overview

The research problem behind VeriTrace AI comes from a simple observation. Suspicious behavior in an AI application does not always mean that a security violation actually occurred.

An LLM may follow a malicious instruction. An agent may attempt to use a restricted tool. A retrieval system may receive a request for information that the user should not be able to access. These events matter, but the final security outcome depends on what happens across the rest of the application.

An authorization control may stop the request. An API may reject it. A database may never return the requested information. In another case, those controls may fail and the protected resource may actually be exposed.

VeriTrace AI investigates whether evidence from these different parts of the system can help distinguish between those outcomes.

The research questions below turn that problem into something that can eventually be tested experimentally.

## Primary Research Question

### RQ1

> **Can multi source security evidence improve the accuracy of verifying whether an AI driven attack resulted in an actual security violation compared with conventional event correlation and AI only analysis?**

This is the main research question for VeriTrace AI.

The important word in this question is **verifying**.

The project is not simply asking whether an AI system can detect suspicious behavior. It is asking whether evidence from the surrounding application can help determine what actually happened after that behavior occurred.

Consider a prompt injection that causes an agent to request a restricted financial record.

If we examine only the model interaction, we may know that the AI attempted something it should not have done. That does not tell us whether the request was authorized, whether the database returned the record, or whether the information reached the user.

VeriTrace AI will therefore examine evidence from multiple parts of the application and compare that approach with simpler ways of analyzing the same event.

The purpose of the comparison is not to assume that the proposed approach is better. The experiments will determine whether using multiple evidence sources actually improves verification and, if it does, under what conditions.

## How the Research Questions Connect

The supporting questions examine different parts of the primary question.

```mermaid
flowchart TD
    RQ1["RQ1<br/>Does multi source evidence improve<br/>security violation verification?"]

    RQ1 --> RQ2["RQ2<br/>Which evidence is most useful?"]
    RQ1 --> RQ3["RQ3<br/>Can evidence relationships<br/>reconstruct attack paths?"]
    RQ1 --> RQ4["RQ4<br/>How does the approach compare<br/>with simpler methods?"]
    RQ1 --> RQ5["RQ5<br/>Can it reduce analyst<br/>validation time?"]

    RQ2 --> E["Experimental Evaluation"]
    RQ3 --> E
    RQ4 --> E
    RQ5 --> E

    E --> C["Research Conclusions"]
```

RQ2 focuses on the evidence itself.

RQ3 focuses on the relationships between events.

RQ4 focuses on measurable performance.

RQ5 focuses on whether the approach is useful to a security analyst.

Together, these questions provide different ways of evaluating the central idea behind VeriTrace AI.

## RQ2: Which Evidence Is Most Useful?

> **Which types of evidence are most useful for distinguishing attempted attacks from successful security violations?**

VeriTrace AI may collect evidence from several parts of an application, but that does not mean every source will be equally useful.

For example, an LLM trace may show that a model followed a malicious instruction. An authorization record may show whether the resulting action was permitted. A database audit event may show whether a protected record was actually accessed.

These pieces of evidence answer different questions.

This research question will investigate which evidence sources contribute most to determining the actual security outcome.

Possible evidence includes:

* model and LLM activity
* RAG retrieval events
* agent decisions
* tool invocations
* user and service identities
* session and request information
* authorization decisions
* API activity
* database access
* security telemetry

The experiments should also investigate combinations of evidence.

An authorization decision alone may be useful, for example, but an authorization decision connected to an identity, API request, and database event may provide a stronger basis for verification.

The goal is not necessarily to prove that collecting more evidence is always better.

Some evidence may be redundant. Some may be unreliable or unavailable. Some may contribute very little to the final decision.

RQ2 should help determine what evidence is actually necessary for reliable verification.

## RQ3: Can the Attack Path Be Reconstructed?

> **Can relationships among identity, authorization, tool use, API activity, retrieval, and data access be used to reconstruct multi step attack paths accurately?**

Determining whether an attack succeeded tells us the outcome, but it does not necessarily explain how that outcome was reached.

An AI related security event may involve several connected actions.

A malicious input may influence an LLM. The resulting model behavior may affect an agent decision. The agent may invoke a tool. That tool may send an API request. The request may pass through authorization before reaching a database or another protected resource.

The research needs to determine whether these events can be connected accurately.

This is different from simply placing logs in chronological order.

Two events occurring close together in time do not necessarily belong to the same attack. A realistic application may have several users, sessions, requests, agents, and background processes operating at the same time.

The reconstruction process may therefore need to consider relationships such as identity, session, request, trace, resource, tool, and authorization information.

For a blocked attack, the reconstructed path should show where the interaction was stopped.

For a successful attack, the path should show the sequence of events that led to the security impact.

RQ3 will investigate how accurately VeriTrace AI can reconstruct these relationships when the true attack path is known in advance.

## RQ4: How Does the Approach Compare With Simpler Methods?

> **How does the proposed evidence driven approach compare with simpler correlation methods in precision, recall, false positives, false negatives, and path reconstruction accuracy?**

A new approach is only meaningful if it can be evaluated against reasonable alternatives.

VeriTrace AI will therefore not be evaluated in isolation.

The initial baseline approaches are:

1. Timestamp only correlation
2. Session or request based correlation
3. Timestamp plus session correlation
4. LLM only security analysis
5. The proposed multi source evidence driven approach

These baselines may change after the literature review if existing research identifies more appropriate comparison methods.

The important point is that the proposed approach should not be given an artificially easy comparison.

For example, imagine that several events occur at approximately the same time. A timestamp based method might incorrectly connect unrelated activity to the attack.

A session based method may perform better if the relevant events share a session identifier.

The proposed method may benefit from additional relationships such as identity, request information, authorization decisions, tool calls, retrieval events, and resource access.

Whether those additional relationships actually produce better results must be measured rather than assumed.

RQ4 will therefore provide much of the quantitative evidence needed to answer RQ1.

## RQ5: Does Verification Help the Analyst?

> **Can automated verification and attack path reconstruction reduce the time required for an analyst to validate and prioritize AI security findings?**

Technical accuracy is important, but a security system also needs to provide useful information to the person investigating the finding.

Suppose a security analyst receives an alert saying that a prompt injection occurred.

The analyst may still need to inspect several systems to determine what happened. They might need to review the model trace, find the relevant tool invocation, identify the API request, check the authorization decision, and determine whether a protected resource was actually accessed.

If VeriTrace AI can connect that evidence and reconstruct the relevant attack path, the analyst may be able to reach the correct conclusion more quickly.

That possibility needs to be tested.

RQ5 therefore looks beyond detection accuracy and asks whether the proposed approach can make security investigation more efficient.

This question will eventually require a careful experimental design because analyst time can be affected by many factors, including experience, interface design, case complexity, and familiarity with the environment.

For that reason, the exact method for evaluating RQ5 should be finalized later rather than assumed at this stage.

## Working Research Hypothesis

The project begins with the hypothesis that evidence from multiple layers of an AI application may provide a more reliable basis for security verification than examining AI behavior or simple event relationships alone.

In practical terms, the expectation is that connecting evidence about what the AI attempted with evidence about what the surrounding system actually allowed and executed may make it easier to distinguish between:

* suspicious behavior with no resulting action
* an attempted action that was blocked
* an action that was executed
* an action that produced a verified security impact

This remains a research hypothesis.

It should not be treated as a conclusion about VeriTrace AI.

The experiments may support the hypothesis, partially support it, or show that the additional evidence does not provide enough improvement to justify the added complexity.

All of those outcomes are valid research results.

## What Needs to Be Measured

The research questions need measurable outcomes so that the project does not become only a demonstration of a working prototype.

The current roadmap identifies several measurements that can be used during evaluation.

### Precision

How often findings reported as valid security violations are actually valid according to the experiment's ground truth.

### Recall

How many of the real security violations in the experiment are correctly identified.

### False Positive Rate

How often benign behavior, unsuccessful attacks, or blocked attacks are incorrectly classified as successful security violations.

This measurement is particularly important to the VeriTrace AI research problem because one of the project's goals is to preserve the difference between suspicious behavior and verified impact.

### False Negative Rate

How often a real security violation occurs but the verification method fails to identify it.

### Verification Accuracy

How accurately the system distinguishes between attempted, blocked, and successful attacks.

### Attack Path Accuracy

How accurately the reconstructed attack path represents the path that actually occurred during the experiment.

### Edge Level Accuracy

How accurately the system identifies individual relationships between events in the reconstructed attack path.

### Reproducibility

Whether repeated tests can produce sufficiently consistent evidence and conclusions to support meaningful evaluation.

### Analyst Triage Time

How long it takes an analyst to reach the correct conclusion about a security finding.

The final definitions and calculation methods for these measurements will be documented in the evaluation plan.

## Ground Truth

The research questions cannot be answered reliably without knowing what actually happened during each experiment.

For this reason, VeriTrace AI will use a controlled environment with known expected outcomes.

For example, an authorized request should remain allowed.

An unauthorized request should normally be denied.

A prompt injection may successfully influence model behavior while still failing to access protected information.

A deliberately vulnerable authorization scenario may allow a restricted resource to be accessed.

Because the experiment controls these conditions, the expected outcome can be recorded before the test is executed.

That expected outcome becomes the ground truth against which VeriTrace AI and the baseline approaches can be evaluated.

This is important because the project is trying to measure whether a security conclusion is correct, not simply whether the prototype produces a convincing explanation.

## Relationship Between Questions and Evidence

Each research question requires a different part of the experimental evidence.

| Research Question | Main Focus | Evidence Needed |
| --- | --- | --- |
| RQ1 | Overall verification | Ground truth, predicted outcome, evidence from multiple layers |
| RQ2 | Evidence usefulness | Individual evidence sources and combinations of sources |
| RQ3 | Attack path reconstruction | Event relationships and known ground truth paths |
| RQ4 | Comparative performance | Results from VeriTrace AI and baseline approaches |
| RQ5 | Analyst usefulness | Investigation results, correctness, and analyst triage time |

This mapping will become more detailed when the methodology and evaluation plan are developed.

## Relationship Between RQ1 and the Supporting Questions

RQ1 remains the central question.

RQ2 helps explain **why** the approach may or may not work by identifying which evidence contributes to verification.

RQ3 examines whether that evidence can also explain **how** an attack moved through the application.

RQ4 determines whether the proposed approach performs better, worse, or similarly to the selected baseline methods.

RQ5 asks whether the resulting verification and attack path are useful in a practical security investigation.

The project should avoid allowing the supporting questions to become separate research projects.

They exist to help answer RQ1.

## What We Are Not Claiming Yet

These research questions describe what VeriTrace AI intends to investigate. They do not establish that the proposed approach is new or that it will outperform existing methods.

The literature review still needs to determine what related approaches already exist.

It may reveal research that already uses some forms of multi source evidence, provenance, event correlation, causal analysis, attack graphs, security telemetry, or AI specific monitoring.

If that happens, the research questions, baselines, terminology, or proposed method may need to be refined.

That is expected.

The purpose of the literature review is not to find papers that support an already fixed conclusion. It is to determine what is already known and where VeriTrace AI can make a defensible contribution.

## Current Research Questions

At this stage, the project will proceed with the following working questions:

**RQ1:** Can multi source security evidence improve the accuracy of verifying whether an AI driven attack resulted in an actual security violation compared with conventional event correlation and AI only analysis?

**RQ2:** Which types of evidence are most useful for distinguishing attempted attacks from successful security violations?

**RQ3:** Can relationships among identity, authorization, tool use, API activity, retrieval, and data access be used to reconstruct multi step attack paths accurately?

**RQ4:** How does the proposed evidence driven approach compare with simpler correlation methods in precision, recall, false positives, false negatives, and path reconstruction accuracy?

**RQ5:** Can automated verification and attack path reconstruction reduce the time required for an analyst to validate and prioritize AI security findings?

These questions are working research questions rather than permanent ones.

They should be reviewed again after the literature review. If existing research shows that a question has already been answered, uses better terminology, or suggests a more meaningful comparison, the question should be refined before the experimental methodology is finalized.

## Next Step

With the research problem and research questions defined, the project now has a clearer idea of what needs to be investigated.

The next stage is not to prove the proposed approach.

The next stage is to understand what has already been done.

The literature review will examine research, frameworks, benchmarks, and relevant security approaches to understand how LLM, RAG, and agentic security is currently tested and monitored, what evidence existing approaches use, how successful attacks are verified, whether attack paths are reconstructed, and how those approaches are evaluated.

That work will determine whether the current research questions need to change and, more importantly, whether VeriTrace AI has a research gap that can be supported by evidence rather than assumption.
