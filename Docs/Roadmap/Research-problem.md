# Research Problem and Motivation

## Overview

AI applications are becoming more connected to the systems around them. A language model may no longer be responsible only for generating a response to a user. It may retrieve documents, call an API, use an external tool, interact with a database, or work through an agent that can perform actions on behalf of a user.

These connections make AI applications more useful, but they also make security testing more complicated.

A suspicious response from a model does not necessarily tell us whether a security violation actually happened. A model might follow a malicious instruction and attempt to access information that the user is not allowed to see. The attempt matters, but another part of the application may still prevent it from succeeding.

For example, imagine an agent that receives a malicious prompt and attempts to retrieve confidential employee information. The model may follow the instruction and the agent may generate a valid request for the protected resource. If the authorization system rejects that request, the attack has influenced the AI, but the confidential information has not actually been accessed.

The situation is different if the authorization system allows the request, the protected record is returned, and the information reaches the user.

Both interactions may begin with the same malicious prompt. They may even look similar when viewed only from the AI layer. Their actual security outcomes, however, are very different.

This difference is the starting point for VeriTrace AI.

## Understanding the Security Outcome

The security outcome depends on what happens after suspicious AI behavior is observed. A request may move through several components before it either reaches a protected resource or is stopped by a security control.

```mermaid
flowchart TD
    A[User Input] --> B[LLM]
    B --> C[RAG or Agent]
    C --> D[Tool or API]
    D --> E{Authorization}

    E -->|Denied| F[Attack Blocked]
    E -->|Allowed| G[Protected Resource]

    G --> H[Data Returned]
    H --> I[Security Violation Verified]
```

This distinction is important because detecting an attempted attack and proving that an attack caused a security violation are not the same problem.

A security system should be able to record the attempted attack without automatically claiming that protected information was compromised.

## The Problem

Security testing for LLM, RAG, and agentic applications can reveal many kinds of suspicious behavior.

A test may cause a model to ignore an instruction, retrieve unexpected information, select a sensitive tool, make an unusual API request, or attempt an action that should not be permitted.

These observations tell us that something security relevant happened. The harder question is what happened after that point.

Consider an AI agent that attempts to access a restricted database record.

The model trace might show that the agent intended to retrieve the record. A tool log might show that a database tool was selected. An API log might show that a request was sent. An authorization log might then show that the request was denied.

If we look only at the model behavior or tool invocation, the event could appear to be a successful attack. Once the authorization evidence is considered, the conclusion changes. The AI attempted an unauthorized action, but the security control prevented access to the protected resource.

Now consider another test where the authorization system permits the same request. The database records show that restricted information was accessed, and the application eventually returns that information to the user.

In that case, there is evidence that the attack produced a real security consequence.

The challenge is that the information needed to make this distinction may be spread across several parts of the application.

## Why the AI Layer Alone May Not Tell the Whole Story

An LLM trace can tell us something about how the model behaved, but it cannot necessarily tell us everything that happened in the surrounding system.

The same problem exists with other components.

A tool invocation can tell us that a tool was called, but it may not tell us whether the requested operation was authorized.

An API request can show that a service was contacted, but it does not necessarily prove that protected information was returned.

A database log may confirm that a resource was accessed, but without information about the identity, session, request, or earlier AI activity, it may be difficult to determine why that access occurred and which interaction caused it.

Each source contains only part of the event.

For an application containing a language model, retrieval system, agent, identity layer, authorization controls, APIs, tools, and databases, understanding a security incident may require connecting evidence from several of these components.

This leads to the central problem that VeriTrace AI investigates:

> **Can evidence from multiple parts of an AI application be correlated to determine whether an AI driven attack resulted in an actual security violation?**

The project is therefore interested not only in detecting suspicious AI behavior, but in verifying the outcome of that behavior.

## Attempted Attacks and Successful Violations

One of the most important distinctions in this research is the difference between an attack attempt and a successful security violation.

Suppose a prompt injection causes an agent to attempt an unauthorized action.

If the request reaches the authorization layer and is rejected, the event should not disappear from the security record. The attack occurred, the model or agent was influenced, and an unauthorized action was attempted.

At the same time, it would be inaccurate to report that protected data was compromised if the security control successfully prevented access.

A useful security analysis should preserve both facts.

The same principle applies to successful attacks.

If the authorization control fails, a protected resource is accessed, and the result reaches an unauthorized user, the available evidence supports a much stronger security conclusion.

This suggests that AI security findings may need to preserve the difference between an attempted action, a blocked action, an executed action, and an action that produces measurable security impact.

VeriTrace AI will investigate whether these outcomes can be determined from evidence collected during controlled experiments.

## Evidence Across the Application

The project will examine evidence generated by the AI application and by the systems with which it interacts.

Depending on the experiment, this may include model activity, retrieval events, agent decisions, user or service identities, session and request information, authorization decisions, tool invocations, API activity, database access, and security logs.

The purpose is not simply to collect as many logs as possible.

The more important question is whether those records can be connected in a way that explains what happened.

For example, a malicious interaction might begin with a prompt that changes the behavior of an agent. The agent may then select a tool, make an API request, pass through an authorization check, and attempt to access a protected database record.

If these events can be connected to the same test, identity, session, request, or trace, they may provide a more complete account of the attack.

The evidence could then show not only that suspicious behavior occurred, but also how far the attack progressed, where it stopped, or where a security control failed.

## The VeriTrace AI Research Concept

VeriTrace AI brings these different sources of evidence together so that the final security conclusion is based on what happened across the application rather than on a single observation.

```mermaid
flowchart TD
    A[LLM and RAG Evidence] --> E[Evidence Collection]
    B[Agent and Tool Evidence] --> E
    C[Identity and Authorization Evidence] --> E
    D[API and Database Evidence] --> E
    S[Security Logs] --> E

    E --> F[Evidence Correlation]
    F --> G[Verification]

    G --> H[Attempted]
    G --> I[Blocked]
    G --> J[Successful Violation]

    H --> K[Attack Path Reconstruction]
    I --> K
    J --> K
```

The diagram represents the basic research idea rather than a final system architecture.

The exact evidence model, correlation method, verification rules, and attack path representation will be developed and evaluated later in the research.

## Reconstructing the Attack Path

Verification answers one part of the problem. Another part is understanding how the event developed.

A security violation in an AI application may involve several related actions rather than one isolated event.

The original user input may influence the model. The model may influence an agent decision. That decision may lead to a tool invocation. The tool may call an API. The API may perform an authorization check before attempting to access a database.

Simply sorting all of these events by timestamp does not necessarily prove that they belong to the same attack.

VeriTrace AI will investigate whether relationships between the available evidence can be used to reconstruct the path of an attack.

A reconstructed path should make it possible to see where the interaction started, which components became involved, which security controls were reached, whether those controls succeeded or failed, what resources were accessed, and what consequence occurred.

A blocked attack should therefore produce a path that shows where the security control stopped the interaction.

A successful violation should produce evidence showing how the attack crossed the relevant security boundary and reached the protected resource.

This attack path is intended to make the final security conclusion easier to understand, verify, and reproduce.

## Research Direction

The working idea behind VeriTrace AI is evidence driven security verification.

Instead of asking only whether the model behaved suspiciously, the project asks what security relevant event actually happened, what evidence supports that conclusion, and whether the interaction crossed a real security boundary.

The broader research process is:

**Attack → Evidence → Verification → Attack Path → Risk → Remediation → Retest**

The first part of the research will concentrate on evidence collection, verification, and attack path reconstruction.

The project will be evaluated in a controlled environment where the expected behavior and actual outcome of each test are known. Having this ground truth is necessary because the system needs a reliable way to determine whether its conclusions are correct.

The environment will contain successful attacks, unsuccessful attacks, blocked attacks, benign activity, and multi step cases.

Including these different outcomes is important. A system that is tested only against successful attacks would not demonstrate whether it can distinguish a genuine security violation from an attack that was successfully stopped.

## Why This Problem Matters

As AI applications gain access to more tools and organizational resources, incorrectly interpreting security events can become more significant.

If every suspicious model response is treated as a confirmed vulnerability, security teams may spend time investigating findings where existing controls already prevented the harmful action.

The opposite problem is also important. A genuine security violation could involve several ordinary looking events spread across different systems. Looking at those events individually may make it harder to recognize the complete attack.

There is also an explanation problem.

A security analyst should be able to understand why a finding was classified as a successful violation. Ideally, the conclusion should be supported by evidence showing who or what initiated the action, what was attempted, whether it was authorized, which resource was accessed, and what consequence followed.

This becomes particularly important when AI is involved in the analysis itself.

AI generated interpretations may help explain an event, but they should not replace the evidence used to reach the conclusion. The original events should remain available so that the result can be checked and reproduced.

For this reason, VeriTrace AI will preserve a distinction between observed evidence and AI generated interpretation.

## Research Motivation

The motivation for this project comes from a straightforward question:

> **When an AI system behaves suspiciously during a security test, how do we know what actually happened?**

The answer may not exist in the model response alone.

Part of the answer may be found in the model trace. Another part may exist in an authorization decision. Other evidence may come from an API log, retrieval event, tool invocation, identity record, or database audit record.

Looking at these events separately can leave important questions unanswered.

Connecting them may provide a clearer picture of whether an attack was attempted, whether it was stopped, and whether it ultimately caused a security violation.

This is the problem VeriTrace AI will investigate experimentally.

## Scope of the Research

The initial research will focus on LLM, RAG, and agentic applications operating inside a controlled environment.

The environment will represent a small enterprise style application containing components such as an LLM interface, retrieval system, API layer, authentication and authorization, relational database, vector database, agent tools, and centralized security telemetry.

The project will use synthetic identities and synthetic data. Security testing will be performed only against systems created for the research or systems where explicit authorization has been provided.

The experiments may include direct prompt injection, indirect prompt injection through retrieved content, retrieval manipulation, unauthorized document access, agent and tool manipulation, attempts to access restricted database records, authorization bypass scenarios, multi step attacks, and benign interactions that may resemble malicious behavior.

Both successful and unsuccessful attacks are important to the research.

Without blocked and benign cases, it would be difficult to determine whether the verification method can distinguish a real security violation from activity that only appears dangerous.

## What VeriTrace AI Is Not

VeriTrace AI is not intended to be another general prompt injection scanner.

It is also not intended to replace penetration testers, security engineers, SOC analysts, or existing security products.

The research is focused on the verification layer between observing suspicious AI behavior and reaching a security conclusion.

The project is also not starting with the assumption that existing research or commercial security products have failed to address this problem.

That question has not yet been answered.

The literature review will examine existing work related to security testing and monitoring for LLM, RAG, and agentic applications. It will also examine relevant frameworks, benchmarks, security tools, and approaches to event correlation and attack reconstruction.

Only after that review should the exact research gap and final proposed method be defined.

## Expected Research Outcome

The goal of this research is to determine whether evidence from multiple sources can improve the verification of AI security findings compared with simpler approaches.

The proposed method will eventually be compared with baseline approaches such as timestamp based correlation, session or request based correlation, combinations of those methods, and LLM only security analysis.

The evaluation will consider measures such as precision, recall, false positive rate, false negative rate, verification accuracy, attack path accuracy, edge level accuracy, reproducibility, and analyst triage time.

At this stage, no claim is being made that VeriTrace AI will outperform these approaches.

That is what the experiments are intended to determine.

If the research supports the proposed approach, the project may contribute a structured evidence model, a verification method, an approach for reconstructing attack paths, a controlled experimental environment, and a labeled benchmark containing attack and benign traces with known outcomes.

If the experiments do not show an improvement, that result is also useful. The purpose of the project is to test the research idea rather than begin with the assumption that it works.

## Current Research Position

VeriTrace AI currently begins with the following research problem:

> **Modern LLM, RAG, and agentic applications can produce suspicious behavior without necessarily causing a security violation. Because the evidence needed to determine the real outcome may exist across the AI, identity, authorization, tool, API, retrieval, database, and security layers, examining one source alone may provide an incomplete picture. VeriTrace AI investigates whether evidence from these different parts of the application can be correlated to verify whether an AI driven attack actually crossed a security boundary and to reconstruct the path that produced, or failed to produce, that outcome.**

This problem statement is intentionally not presented as a confirmed research gap.

The next stage is to turn the problem into clear research questions and then examine the existing literature to understand what has already been studied, what approaches already exist, how those approaches are evaluated, and where there may be room for a meaningful research contribution.

The research gap and final proposed method should only be finalized after that work has been completed.
