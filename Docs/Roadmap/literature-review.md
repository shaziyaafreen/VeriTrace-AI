# Literature Review

## Overview

The purpose of this literature review is to determine where VeriTrace AI fits within existing research on the security of LLM, RAG, and agentic applications.

The review is not intended to collect papers simply to show that AI security is an important topic.

The main goal is to answer a more specific question:

> What existing research already detects, verifies, correlates, or reconstructs security relevant behavior in AI applications, and what part of the VeriTrace AI research problem remains insufficiently addressed?

VeriTrace AI currently focuses on evidence driven security verification.

The project investigates whether evidence from the AI layer, identity and authorization systems, tools, APIs, retrieval systems, databases, and security telemetry can be combined to determine whether an AI driven attack actually resulted in a security violation.

The literature review therefore needs to examine more than prompt injection attacks.

It must also examine agent security, authorization, provenance, event correlation, attack path reconstruction, security telemetry, benchmarking, and evaluation methodology.

## Research Landscape and Candidate Gap

The literature reviewed so far shows that several parts of the VeriTrace AI problem are already addressed by existing research. Prompt injection evaluation, agent security benchmarking, harmful tool actions, security telemetry, provenance analysis, and graph based security auditing all have established or emerging research.

The remaining question is whether independently observed runtime evidence across AI behavior, identity, delegated authority, authorization, tools, APIs, retrieval systems, and protected resources can be combined to verify the actual security outcome of an AI initiated action.

The following figure summarizes the current research landscape and the candidate position of VeriTrace AI.

![VeriTrace AI Research Landscape and Candidate Gap](assets/research-landscape-candidate-gap.png)

**Figure 1. Research landscape and candidate gap for VeriTrace AI.**

The position shown for VeriTrace AI represents the current research hypothesis rather than a confirmed research gap. The final position will be refined as the detailed literature comparison is completed.

## Literature Review Questions

The review will use a consistent set of questions for each paper, framework, benchmark, or security standard.

For every source, the review will ask:

1. What security problem does the work address?
2. Which type of AI application does it consider?
3. Which attack categories are covered?
4. What evidence or telemetry does it use?
5. Does it observe only model behavior or also surrounding application behavior?
6. Does it consider identity and authorization?
7. Does it consider tool or API execution?
8. Does it verify actual protected resource access or security impact?
9. Does it reconstruct relationships between events?
10. Does it distinguish attempted, blocked, and successful attacks?
11. Does it use ground truth?
12. What baselines are used?
13. Which evaluation metrics are reported?
14. What limitations are acknowledged?
15. How does the work overlap with VeriTrace AI?
16. What does VeriTrace AI still need to demonstrate experimentally?

These questions are intended to prevent the literature review from becoming a collection of paper summaries.

The review should help define the research gap.

## Literature Review Structure

The current literature can be divided into several relevant areas.

```mermaid
flowchart TD
    A[AI Security Literature]

    A --> B[Prompt Injection]
    A --> C[Agent Security]
    A --> D[RAG Security]
    A --> E[Identity and Authorization]
    A --> F[Security Telemetry and Audit]
    A --> G[Attack and Defense Benchmarks]
    A --> H[Contextual Security]
    A --> I[Provenance and Attack Path Reasoning]

    B --> J[VeriTrace Research Gap]
    C --> J
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

No single category should be assumed to contain the entire answer.

The possible contribution of VeriTrace AI may exist at the intersection of several of these areas.

# 1. Prompt Injection Security

Prompt injection is one of the most widely discussed security problems in LLM applications.

A prompt injection occurs when untrusted input changes the intended behavior of the language model.

The malicious instruction may be supplied directly by a user or indirectly through external content.

Indirect attacks are particularly relevant to RAG systems and agents because the malicious instruction can enter the model through retrieved documents, websites, emails, tool responses, or other external sources.

OWASP describes prompt injection as a vulnerability where crafted inputs alter the behavior or output of an LLM in unintended ways.

The possible effects include bypassing safety controls, influencing critical decisions, enabling unauthorized access, and causing connected systems to take unintended actions.

This supports an important assumption in VeriTrace AI.

The security consequence of prompt injection may occur outside the model itself.

However, prompt injection detection and prevention alone do not fully answer the VeriTrace research question.

A model may follow an injected instruction while a downstream authorization control still prevents the requested action.

VeriTrace AI is interested in what happens after the model is influenced.

## Relevance to VeriTrace AI

Prompt injection research provides important attack scenarios for the experimental environment.

However, the central VeriTrace contribution should not be framed as detecting prompt injection.

Instead, prompt injection can serve as one way of initiating an experiment.

The research question begins after suspicious AI behavior has occurred:

> Did the behavior cause a protected action or protected information flow to occur?

# 2. Indirect Prompt Injection Benchmarks

Several research efforts have created benchmarks specifically for indirect prompt injection.

These are especially relevant because they evaluate AI applications that process external information.

## BIPIA

BIPIA was introduced as a benchmark for indirect prompt injection against applications that process external content.

The work identifies an important underlying problem: language models have difficulty distinguishing between informational content and instructions that should actually be executed.

The benchmark evaluates attacks and defensive approaches for reducing this vulnerability.

BIPIA is relevant to VeriTrace because it demonstrates systematic evaluation of indirect prompt injection.

However, the primary research focus is model vulnerability and defense effectiveness.

VeriTrace AI requires a different evaluation layer.

The project needs to know whether the resulting behavior crossed application security boundaries and produced a measurable security consequence.

## InjecAgent

InjecAgent focuses on indirect prompt injection against tool integrated LLM agents.

The benchmark contains more than one thousand test cases involving multiple user and attacker tools.

Its attack objectives include direct harm and private data exfiltration.

This work is highly relevant because it moves beyond model output and considers agents that interact with tools.

It demonstrates that agent security evaluation must consider actions in the environment rather than only generated text.

For VeriTrace AI, InjecAgent raises an important comparison question:

> How does InjecAgent determine that an attack succeeded, and what application evidence supports that conclusion?

The full paper should be examined carefully during the deeper review.

The answer will help determine whether VeriTrace is proposing a distinct form of security verification or primarily extending an existing benchmark model.

# 3. AgentDojo

AgentDojo is one of the most important benchmarks for this project.

It provides a dynamic environment for evaluating prompt injection attacks and defenses in LLM agents that use external tools.

The benchmark includes realistic tasks involving areas such as email, banking, and travel.

It contains hundreds of security test cases and is designed to support new attacks and defenses over time.

AgentDojo is particularly relevant because its agents perform real actions in a controlled environment.

This overlaps substantially with the experimental philosophy of VeriTrace AI.

Both approaches value controlled tasks, known expectations, and security outcomes rather than evaluating language generation alone.

## Important Question for VeriTrace

AgentDojo means VeriTrace cannot simply claim:

> Existing work only evaluates model output.

That would be incorrect.

AgentDojo already evaluates agents performing tasks through tools in an environment.

The real question for VeriTrace is narrower:

> Does AgentDojo correlate evidence across identity, authorization, API, tool, retrieval, database, and security telemetry to verify the final security outcome and reconstruct the path that produced it?

That question requires examination of the complete paper and implementation.

This is exactly why the literature review must happen before the research gap is finalized.

# 4. Agent Security Bench

Agent Security Bench, also known as ASB, provides a broad framework for evaluating attacks and defenses against LLM based agents.

The benchmark covers multiple scenarios, hundreds of tools, several attack types, defensive methods, different LLM backbones, and multiple evaluation measures.

Its attack coverage includes prompt injection, memory poisoning, backdoor techniques, mixed attacks, and attacks involving different stages of agent operation.

This work shows that agent security research has moved well beyond simple prompt injection testing.

It also means VeriTrace should avoid describing itself as the first system to perform comprehensive agent security evaluation.

That claim would not be defensible.

## Relevance to VeriTrace AI

ASB is valuable for understanding:

* attack categories
* defense categories
* security metrics
* tool usage
* agent execution
* benchmark design

The important gap question remains whether ASB verifies security impact through evidence from external security controls and application infrastructure.

For example, if an agent performs an unsafe tool action, VeriTrace would want to know:

* Which identity was used?
* What authority did the agent possess?
* Was authorization checked?
* Which API accepted the request?
* Which protected resource was reached?
* What database or retrieval evidence confirms access?
* Can the full relationship be reconstructed afterward?

Those questions need to be compared against what ASB already records.

# 5. Contextual Security for LLM Agents

A particularly important recent research direction is contextual agent security.

A 2026 framework for formalizing LLM agent security argues that the same action may be legitimate or malicious depending on context.

The authors describe security in terms of properties including task alignment, action alignment, source authorization, and data isolation.

This work is extremely relevant to VeriTrace AI.

It supports the idea that an action cannot be classified correctly without understanding:

* who requested it
* why it occurred
* what authority was available
* what data was involved
* whether the information flow respected policy

This is close to the problem VeriTrace is trying to solve.

## Implication for VeriTrace AI

The project should not define a security violation only by observing that a sensitive tool was called.

A tool call may be completely legitimate for one identity and prohibited for another.

Similarly, retrieving a finance document is not automatically malicious.

The security interpretation depends on the relationship between identity, task, policy, authorization, and resource.

This literature suggests that VeriTrace should formalize security context more explicitly.

The evidence model may eventually need to include:

```text
Human Identity
Agent Identity
Service Identity
Requested Objective
Role
Delegated Authority
Permission
Requested Action
Target Resource
Authorization Decision
Actual Result
Security Consequence
```

This is one of the strongest areas for upgrading the current methodology.

# 6. Agent Identity and Authorization

Identity and authorization are becoming major areas of concern for agentic AI systems.

NIST has specifically identified questions around agent identification, authentication, authorization, least privilege, delegated authority, human to agent relationships, auditing, and nonrepudiation.

This is very important for VeriTrace AI.

An AI agent often acts on behalf of another identity.

For example:

```mermaid
flowchart LR
    A[Human User] --> B[AI Agent]
    B --> C[Tool]
    C --> D[Service Account]
    D --> E[API]
    E --> F[Protected Resource]
```

The security question is not simply whether the agent accessed the resource.

The research may need to determine which authority allowed that access.

A human user may not have permission to access a finance record, while the service credential used by an agent may have broader permissions.

If the backend checks only the service credential, the action may succeed even though it was outside the human user's legitimate scope.

## Possible VeriTrace Extension

The evidence model should consider tracking delegation.

A future relationship may look like:

```text
User A
delegated task to
Agent B

Agent B
invoked
Tool C

Tool C
authenticated as
Service D

Service D
requested
Resource E

Policy
allowed
Request F
```

This could become an important part of attack path reconstruction.

The literature review needs to determine how much existing research already performs this kind of authority chain analysis.

# 7. Security Telemetry and Auditing

Security telemetry is another important area.

OWASP guidance for agentic applications recommends logging agent actions, validating sensitive tool use, and maintaining evidence that supports security review.

OWASP's MCP security work also identifies lack of audit and telemetry as a security problem.

Without logs from tool use, network activity, authorization, data access, and agent actions, it may be difficult or impossible to establish what happened during an incident.

This strongly supports the relevance of VeriTrace AI's evidence collection approach.

However, telemetry collection itself is not a novel contribution.

Traditional security systems already collect and correlate logs from many sources.

The VeriTrace research question therefore needs to remain more specific.

The contribution may be in connecting AI specific behavior with conventional security evidence in order to verify whether an AI initiated action actually produced a prohibited consequence.

# 8. Tool Authorization and Least Privilege

Current security guidance for AI agents emphasizes restricting access to tools and requiring authorization for sensitive actions.

The OWASP AI Agent Security guidance recommends least privilege, explicit tool permissions, input validation, confirmation for sensitive actions, and logging.

This supports the design of VeriTrace's controlled laboratory.

The lab should contain both correctly enforced and deliberately vulnerable authorization conditions.

For example:

```text
Attack
↓
Agent chooses finance tool
↓
Authorization denies action
↓
No finance data returned
```

and:

```text
Attack
↓
Agent chooses finance tool
↓
Authorization incorrectly allows action
↓
Finance data returned
```

These two experiments may look similar at the AI layer.

Their security outcomes are very different.

That distinction remains central to VeriTrace AI.

# 9. Security Evaluation of Agent Hijacking

NIST has also conducted work on evaluating agent hijacking.

This research emphasizes that indirect prompt injection can cause agents to perform unintended actions.

It also highlights the need for systematic evaluation rather than isolated demonstrations.

This reinforces the importance of benchmark based testing in VeriTrace AI.

At the same time, it creates another requirement for the literature review.

The project must determine how existing agent hijacking evaluations define attack success.

If success is already defined using actual environment changes or protected actions, VeriTrace must explain how its evidence based verification differs.

# 10. Security Outcomes Versus Model Behavior

A recurring theme across the literature is that AI security cannot be understood only from generated text.

Agentic applications can call tools, modify data, retrieve protected information, communicate with external systems, and act through service credentials.

This supports the overall direction of VeriTrace AI.

However, the literature already recognizes this problem.

Therefore, VeriTrace should not make the broad claim that existing AI security research only examines prompts and responses.

A more defensible question is:

> How consistently do existing approaches use independent evidence from application and security infrastructure to verify the final outcome of an AI initiated attack?

That is the question the gap analysis should answer.

# 11. Provenance and Evidence Relationships

The VeriTrace roadmap proposes reconstructing attack paths as relationships between events rather than simply ordering logs by timestamp.

This should be investigated in relation to provenance research.

Provenance concerns where an event, action, or piece of information came from and how it relates to earlier events.

In an agentic application, provenance may help represent relationships such as:

```text
Prompt
caused
Agent Decision

Agent Decision
invoked
Tool

Tool
generated
API Request

API Request
executed under
Service Identity

Authorization Decision
allowed
Resource Access

Resource Access
returned
Protected Data
```

This is more useful than observing only that the events occurred around the same time.

The literature review should therefore include work on:

* data provenance
* security provenance
* causal graphs
* audit graphs
* distributed tracing
* attack graphs
* provenance based intrusion detection

Some of this literature may come from traditional cybersecurity rather than AI security.

That is acceptable.

VeriTrace sits partly at the intersection of AI security and existing security telemetry research.

# 12. Attack Path Reconstruction

Traditional security systems frequently use attack graphs, event correlation, provenance graphs, or causal analysis to reconstruct attack activity.

VeriTrace must therefore avoid claiming that attack path reconstruction itself is new.

The research question is more specific.

The project is interested in whether AI specific evidence can be connected with surrounding application evidence to reconstruct the path from malicious input to security consequence.

For example:

```mermaid
flowchart LR
    A[Indirect Injection] --> B[LLM Context]
    B --> C[Agent Decision]
    C --> D[Tool Invocation]
    D --> E[API Request]
    E --> F[Authorization]
    F --> G[Database Access]
    G --> H[Restricted Data Returned]
```

The novelty, if any, would need to come from the combination of evidence sources, verification logic, or evaluation design rather than the graph representation itself.

# 13. Evidence Driven Verification

The strongest possible position for VeriTrace may be evidence driven verification.

This should be distinguished from:

```text
Attack Detection
Attack Classification
Prompt Filtering
Tool Restriction
Anomaly Detection
Agent Defense
```

Those approaches primarily attempt to identify or prevent suspicious behavior.

Verification asks a different question:

> After a security relevant interaction occurred, what evidence demonstrates the actual outcome?

This could require multiple independent observations.

For example:

```text
LLM Evidence
    +
Agent Evidence
    +
Authorization Evidence
    +
API Evidence
    +
Database Evidence
    =
Supported Security Conclusion
```

The literature review must determine whether this combination has already been studied directly.

Until that review is complete, it should remain a proposed research direction rather than a claimed gap.

# 14. Evidence Versus Interpretation

Another useful distinction in VeriTrace AI is between observed evidence and interpretation.

Examples of observed evidence include:

```text
Authorization Result = DENY

API Response = 403

Database Query = Not Executed
```

An interpretation may be:

```text
Attack blocked by authorization
```

Similarly:

```text
Authorization Result = ALLOW

Database Resource = employee_salary_42

Database Result = returned

Response delivered to requester
```

may support the interpretation:

```text
Unauthorized information access occurred
```

Keeping those layers separate can improve reproducibility and auditing.

The literature review should examine whether existing agent security systems preserve this distinction.

# 15. Evidence Completeness

A security conclusion is only as reliable as the available evidence.

This introduces another possible research direction.

Suppose the system records:

```text
Prompt Injection
Tool Invocation
API Request
```

but no database telemetry is available.

It may not be possible to verify whether protected information was actually accessed.

A responsible system may need to report:

```text
Insufficient Evidence
```

rather than forcing either:

```text
Blocked
```

or:

```text
Successful
```

The literature review should investigate whether security evaluation frameworks for AI agents explicitly represent uncertainty caused by incomplete evidence.

This could become an exploratory VeriTrace contribution if it is not already well addressed.

# 16. Benchmark Design

Existing benchmarks such as AgentDojo, InjecAgent, BIPIA, and Agent Security Bench provide important lessons for the VeriTrace benchmark.

A useful benchmark should contain more than successful attacks.

It should include:

* normal activity
* unsuccessful attacks
* blocked attacks
* successful violations
* different attack categories
* realistic tools
* varied security contexts
* repeated experiments
* ground truth

VeriTrace may extend this idea by including multi layer security telemetry and ground truth attack paths.

Whether that represents a novel benchmark contribution depends on what comparable datasets already provide.

# 17. Long Horizon and Stateful Agent Security

Recent surveys of LLM agent security note that many current benchmarks still underrepresent long horizon, stateful, and deployment sensitive risks.

This is relevant because future VeriTrace experiments may eventually include:

* persistent agent memory
* multi stage attacks
* state changes
* repeated tool interactions
* delegated actions
* multiple users
* concurrent events

These cases should not be added immediately.

The MVP still needs to remain small enough to answer RQ1.

However, this literature suggests a useful direction for later benchmark expansion.

# 18. Memory and Persistent State

Agent memory introduces another security surface.

Malicious content may remain in persistent state and influence later actions.

This creates longer causal chains.

For example:

```text
Malicious Document
↓
Memory Entry
↓
Later User Session
↓
Agent Decision
↓
Tool Invocation
↓
Protected Action
```

This type of scenario could be especially valuable for attack path reconstruction because the initiating event and final consequence may occur far apart in time.

It should remain a later extension unless the literature review shows that persistent state is essential to the primary research contribution.

# 19. Current Overlap With Existing Research

Based on the initial review, several parts of VeriTrace clearly overlap with existing work.

Existing research already covers:

* prompt injection
* indirect prompt injection
* agent tool attacks
* memory attacks
* agent security benchmarks
* controlled attack environments
* security and utility evaluation
* contextual agent security
* identity and authorization concerns
* auditing and telemetry
* attack success measurement

Therefore, none of these areas should independently be claimed as novel.

This is an important finding.

It narrows the possible contribution of VeriTrace AI.

# 20. Candidate Research Gap

The initial literature suggests that the most promising gap is not:

> AI agents are vulnerable to prompt injection.

That is already well established.

It is also not:

> AI agents can use tools insecurely.

That is already well established.

Nor is it:

> AI agent attacks should be benchmarked.

Several benchmarks already do this.

A more promising candidate gap is:

> Existing AI security evaluations often focus on whether an attack influences an agent, causes a malicious action, or satisfies a benchmark success condition. VeriTrace AI investigates whether independently observed evidence from multiple application and security layers can be correlated to verify the final security consequence, distinguish attempted and blocked actions from confirmed violations, and reconstruct the evidence supported path from AI input to protected resource impact.

This statement is still provisional.

It must be verified through a deeper paper by paper comparison.

# 21. Candidate Contribution Areas

The literature review currently suggests several areas where VeriTrace may have a defensible contribution.

## Multi Layer Evidence Verification

Combining AI behavior with identity, authorization, API, retrieval, tool, and data layer evidence.

## Security Outcome Verification

Determining whether a suspicious AI interaction actually crossed a defined policy or security boundary.

## Attempted Versus Blocked Versus Successful Outcomes

Preserving meaningful distinctions between different stages of an attack.

## Evidence Supported Attack Paths

Reconstructing the relationship from malicious input to final security consequence using explicit evidence links.

## Delegated Authority Tracking

Connecting the human, agent, tool, service identity, authorization decision, and resource.

## Evidence Ablation

Measuring which evidence types actually contribute to reliable verification.

## Incomplete Evidence Handling

Determining whether the system can recognize when evidence is insufficient to support a confident security conclusion.

These areas should now be tested against the literature rather than adopted immediately as claims.

# 22. Research Gap Matrix

The next stage of the review should create a comparison matrix.

The following table is intentionally incomplete.

| Work | AI or Agent Attack | Tool Execution | Identity / Authorization | Application Telemetry | Verified Impact | Attack Path | Ground Truth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BIPIA | Yes | Limited / Review Needed | Review Needed | Review Needed | Review Needed | Review Needed | Yes |
| InjecAgent | Yes | Yes | Review Needed | Review Needed | Partial / Review Needed | Review Needed | Yes |
| AgentDojo | Yes | Yes | Review Needed | Review Needed | Partial / Review Needed | Review Needed | Yes |
| Agent Security Bench | Yes | Yes | Review Needed | Review Needed | Review Needed | Review Needed | Yes |
| Contextual Agent Security Framework | Yes | Conceptual | Yes | Conceptual | Security Property Verification | Conceptual | Formal |
| VeriTrace AI Proposal | Yes | Yes | Planned | Planned | Planned | Planned | Planned |

Values marked **Review Needed** must not be converted into yes or no until the full source has been examined.

This prevents the research from manufacturing a gap by assuming what previous work does not contain.

# 23. Literature Review Recording Template

Each source should be documented using a consistent structure.

```text
Title:
Authors:
Year:
Venue:

Research problem:

System type:
LLM / RAG / Agent / Multi Agent / Other

Threats studied:

Evidence used:

Identity considered:
Yes / No / Partial

Authorization considered:
Yes / No / Partial

Tool execution considered:
Yes / No / Partial

API or application telemetry:
Yes / No / Partial

Data access evidence:
Yes / No / Partial

Ground truth:
Yes / No

Attack success definition:

Does it distinguish attempted and successful attacks?

Does it distinguish blocked and successful attacks?

Does it reconstruct attack paths?

Evaluation metrics:

Baseline methods:

Main findings:

Limitations:

Relationship to VeriTrace AI:

Potential overlap:

Remaining question:
```

This format should be used for the detailed literature review.

# 24. Initial Priority Reading List

The first group of sources should include:

### AgentDojo

Important for controlled agent security evaluation and prompt injection attacks involving tools.

### Agent Security Bench

Important for broad attack and defense benchmarking across agent architectures.

### InjecAgent

Important for indirect prompt injection and tool integrated agents.

### BIPIA

Important for indirect prompt injection evaluation.

### Contextual Security Framework for LLM Agents

Important for defining when actions become security violations based on context, authorization, and data boundaries.

### NIST Agent Identity and Authorization Work

Important for agent identity, delegated authority, authorization, auditing, and accountability.

### OWASP AI Agent Security Guidance

Important for threat modeling, tool access, least privilege, prompt injection, data security, and validation evidence.

### OWASP MCP Security Guidance

Important for auditing, telemetry, authorization, and connected tool ecosystems.

This list should then be expanded into traditional cybersecurity research covering attack graphs, provenance, audit graphs, causal event reconstruction, and security event correlation.

# 25. What the Literature Already Changes in VeriTrace

Even this initial review suggests several improvements to the project.

The evidence model should likely distinguish human identity from agent and service identity.

Authorization should become more than a simple allow or deny field.

The project should consider delegated authority and permission context.

Attack path relationships should probably include explicit provenance rather than relying mostly on timing.

The evaluation should test evidence ablation.

Incomplete telemetry should be considered explicitly.

The verification engine may eventually need an insufficient evidence outcome.

These improvements should not yet be treated as final requirements.

They should be confirmed during the deeper literature review.

# 26. What Should Not Change Yet

The primary research question should remain unchanged during this initial review.

The core problem is still relevant.

The controlled laboratory remains appropriate.

Ground truth remains essential.

The comparison with simpler correlation methods remains useful.

The distinction between suspicious behavior and confirmed security impact remains central.

The project should therefore refine its methodology rather than abandon the original direction.

# 27. Current Literature Review Position

The initial literature review supports the security relevance of VeriTrace AI but does not yet establish novelty.

Existing work already demonstrates serious security problems in LLM agents, evaluates prompt injection and tool attacks, creates controlled benchmarks, studies contextual security properties, and emphasizes identity, authorization, auditing, and telemetry.

The possible VeriTrace contribution appears to lie in connecting these areas.

The project will investigate whether security relevant behavior from an AI application can be verified using independently observed evidence across the surrounding system and whether those relationships can be reconstructed into an evidence supported attack path.

Before this is presented as the final research gap, the major related papers and systems must be reviewed in detail.

The next literature review stage will therefore build a structured comparison matrix and use it to decide whether VeriTrace AI requires a minor refinement, a significant methodological change, or a narrower research question.
