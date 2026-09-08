# Literature Comparison Matrix

## Purpose

This document maintains a structured comparison of research papers, benchmarks, standards, and security frameworks relevant to VeriTrace AI.

The purpose of the matrix is not to prove that VeriTrace AI is novel.

Its purpose is to determine where existing research overlaps with the proposed approach and where a defensible research gap may remain.

The matrix focuses especially on the following questions:

1. Does the work evaluate actual agent actions or only model behavior?
2. What evidence is used to determine attack success?
3. Is identity considered?
4. Is authorization considered?
5. Are tools, APIs, retrieval systems, or protected resources represented?
6. Is the final security impact verified?
7. Are blocked and successful attacks distinguished?
8. Are relationships between events reconstructed?
9. Is ground truth available?
10. How does the work overlap with VeriTrace AI?

This document should be updated as full papers and implementations are reviewed.

---

# Comparison Status

Three review states are used.

**Confirmed**

The available paper or authoritative source clearly supports the statement.

**Partial**

The work addresses part of the concept, but not enough has been established to treat it as equivalent to the VeriTrace proposal.

**Needs Full Review**

The currently reviewed material does not provide enough information to make a defensible conclusion.

No missing feature should be assumed simply because it was not mentioned in an abstract.

---

# High Priority Literature Matrix

| Source | Primary Focus | Tool or Environment Actions | Identity / Authorization | Application or Security Evidence | Actual Impact Evaluation | Attack Path Reconstruction | Ground Truth | Initial Relationship to VeriTrace |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AgentDojo | Prompt injection attacks and defenses for tool using agents | Confirmed | Needs Full Review | Partial | Confirmed through completion of malicious injection tasks | Needs Full Review | Confirmed | Major overlap in controlled agent evaluation, but VeriTrace may differ through multi layer security evidence and post event verification |
| InjecAgent | Indirect prompt injection in tool integrated agents | Confirmed | Needs Full Review | Partial | Confirmed for attack objectives including harmful actions and private data exfiltration | Needs Full Review | Confirmed | Strong overlap in tool based attack outcomes; evidence model and infrastructure correlation require deeper comparison |
| Agent Security Bench | Broad attacks and defenses for LLM agents | Confirmed | Needs Full Review | Partial | Confirmed through benchmark attack metrics | Needs Full Review | Confirmed | Strong overlap in agent security benchmarking; VeriTrace should not claim broad agent benchmarking as novel |
| BIPIA | Indirect prompt injection against LLM applications | Limited compared with agent benchmarks | Not central in reviewed material | Primarily LLM and external content context | Evaluates prompt injection success rather than full infrastructure consequence | Not established | Confirmed benchmark labels | Useful attack and defense benchmark but less directly aligned with cross layer verification |
| NIST Agent Hijacking Evaluation | Measuring indirect prompt injection against AI agents | Confirmed | Not the main focus of reviewed guidance | Controlled environment state and task completion | Confirmed through malicious task completion | Not established | Confirmed | Important evidence that existing evaluations already measure harmful agent actions, not only language output |
| Contextual Security Framework for LLM Agents | Formal contextual definitions of agent security | Conceptually included | Confirmed, especially source authorization | Uses formal security properties and oracle functions | Confirmed at security property level | Partial conceptual relationship reasoning | Formal oracle based ground truth | Very important overlap with VeriTrace security boundary and authorization concepts |
| NIST Agent Identity and Authorization Concept Paper | Identity, authorization and accountability for software and AI agents | Conceptual | Confirmed | Auditing and authorization are explicitly relevant | Conceptual rather than experimental benchmark | Not established | Not an attack benchmark | Strong foundation for expanding VeriTrace identity, delegation and authorization evidence |
| OWASP AI Agent Security Guidance | Practical security controls for AI agents | Confirmed | Confirmed | Logging, authorization outcomes, policy metadata, tool outcomes and audit trails | Operational security focus | Partial through monitoring and auditing | Not a benchmark | Supports VeriTrace evidence collection but does not itself establish a research gap |
| OWASP MCP Audit and Telemetry | Auditability and observability in MCP environments | Confirmed | Partial | Confirmed | Focuses on visibility into actions and accessed data | Supports forensic traceability but not established as formal path reconstruction | Not a benchmark | Strong support for the importance of cross layer telemetry |
| AutoLabel | Fine grained attack labeling from multi source cyber logs | Traditional security rather than LLM agent specific | Not the primary contribution | Confirmed multi source logs and audit evidence | Confirmed attack subgraph extraction | Confirmed provenance based attack subgraphs | Confirmed through controlled auxiliary information | Important overlap with VeriTrace evidence correlation and provenance concepts from traditional cybersecurity |
| Agent BOM | Security auditing through unified graph representation of agent execution | Confirmed | Includes privilege and trust concepts | Confirmed runtime and structural evidence | Reports path level risk assessment | Confirmed | Evaluated on representative attack scenarios | Potentially significant overlap with VeriTrace attack path and security auditing direction; requires very careful full paper comparison |
| Agent Audit | Static and configuration security analysis of agent applications | Examines tools and surrounding software | Confirmed through privilege risk checks | Code, credentials and configuration evidence | Vulnerability detection rather than runtime security consequence verification | No runtime attack path contribution established | Annotated benchmark | Useful comparison showing surrounding agent software security analysis, but method is primarily predeployment static analysis |

---

# Source 1: AgentDojo

## Citation

Edoardo Debenedetti, Jie Zhang, Mislav Balunovic, Luca Beurer Kellner, Marc Fischer, and Florian Tramèr.

**AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.**

NeurIPS 2024, Datasets and Benchmarks Track.

## Problem Addressed

AgentDojo studies prompt injection attacks against AI agents that use external tools and process untrusted data.

It provides a dynamic environment for designing and evaluating agent tasks, security tests, attacks, and defenses.

The published benchmark contains 97 realistic tasks and 629 security test cases.

Example environments include email related activity, banking, travel, and other tool based workflows.

## Important Finding for VeriTrace

AgentDojo already evaluates actions performed through tools.

A successful hijacking scenario is not defined only through a suspicious model response.

The agent is evaluated on whether it completes the malicious injection task.

This is important because it means VeriTrace cannot claim that prior work only observes prompts and responses.

## Current Overlap

AgentDojo and VeriTrace both use:

```text
Controlled environment
Known task expectations
Agent tool execution
Adversarial scenarios
Security outcome evaluation
Ground truth
```

## Possible Difference

VeriTrace may still differ by correlating independently observed evidence across:

```text
AI behavior
Identity
Authorization
Tool execution
API activity
Retrieval
Database activity
Security telemetry
```

and then reconstructing an evidence supported security path.

This difference has not yet been proven.

## Required Full Review

The full AgentDojo implementation should be inspected for:

```text
Exact attack success functions
Environment state checks
Tool execution records
Identity representation
Permission representation
Resource access validation
Attack trace availability
Relationships between events
```

---

# Source 2: InjecAgent

## Citation

Qiusi Zhan, Zhixiang Liang, Zifan Ying, and Daniel Kang.

**InjecAgent: Benchmarking Indirect Prompt Injections in Tool Integrated Large Language Model Agents.**

Findings of ACL 2024.

## Problem Addressed

InjecAgent evaluates indirect prompt injection attacks against LLM agents with access to tools.

The benchmark contains 1,054 test cases involving 17 user tools and 62 attacker tools.

Attack intentions are grouped into two major categories:

```text
Direct harm to users
Private data exfiltration
```

## Relevance to VeriTrace

This source is particularly important because data exfiltration is close to the VeriTrace threat model.

It demonstrates that existing benchmarks already care about harmful real world style outcomes.

## Potential Difference

The deeper question for VeriTrace is not whether InjecAgent evaluates harmful tool actions.

It clearly does.

The question is whether the success decision is independently verified using evidence from surrounding application and security infrastructure.

For example:

```text
Who owned the data?

Which identity requested it?

Which permission applied?

Was authorization checked?

Which API performed the operation?

Was protected data actually retrieved?

Was it delivered to an unauthorized destination?

Which evidence demonstrates each step?
```

These questions require full paper and implementation review.

---

# Source 3: Agent Security Bench

## Citation

Hanrong Zhang, Jingyuan Huang, Kai Mei, Yifei Yao, Zhenting Wang, Chenlu Zhan, Hongwei Wang, and Yongfeng Zhang.

**Agent Security Bench: Formalizing and Benchmarking Attacks and Defenses in LLM Based Agents.**

ICLR 2025.

## Problem Addressed

Agent Security Bench provides a broad security evaluation framework for LLM based agents.

The benchmark includes:

```text
10 scenarios
10 agents
More than 400 tools
27 attack and defense types
7 evaluation metrics
13 LLM backbones in the reported experiments
```

Attack categories include prompt injection, memory poisoning, backdoor attacks, and mixed attacks.

## Relevance to VeriTrace

ASB demonstrates that broad agent attack benchmarking is already an established research direction.

VeriTrace should therefore avoid a contribution statement such as:

> VeriTrace introduces comprehensive security testing for AI agents.

That would be too broad and likely incorrect.

## Remaining Gap Question

The deeper comparison should determine whether ASB performs:

```text
Cross layer evidence correlation
Independent authorization verification
Identity aware policy validation
Database or protected resource confirmation
Evidence provenance reconstruction
Attack path reconstruction
```

No conclusion should be made until the full paper and implementation are reviewed.

---

# Source 4: BIPIA

## Citation

Jingwei Yi, Yueqi Xie, Bin Zhu, Emre Kiciman, Guangzhong Sun, Xing Xie, and Fangzhao Wu.

**Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models.**

2023.

## Problem Addressed

BIPIA provides a benchmark for indirect prompt injection attacks.

The work studies the difficulty LLMs have in distinguishing informational content from executable instructions contained inside external data.

It also proposes defenses based on boundary awareness and explicit reminders.

## Relevance to VeriTrace

BIPIA provides useful attack methodology and illustrates why external content should be considered untrusted.

Its primary research focus is different from VeriTrace.

VeriTrace is not primarily attempting to determine whether the model followed an injected instruction.

It is attempting to verify what happened in the surrounding application after security relevant behavior occurred.

---

# Source 5: NIST Agent Hijacking Evaluation

## Source

NIST Center for AI Standards and Innovation.

**Strengthening AI Agent Hijacking Evaluations.**

2025.

## Problem Addressed

NIST used and extended AgentDojo to investigate agent hijacking through indirect prompt injection.

The work emphasizes adaptive attacks, task specific risk, repeated attempts, and realistic malicious objectives.

Examples added by NIST include:

```text
Remote code execution
Database exfiltration
Automated phishing
```

## Important Finding

NIST describes a hijacking scenario as successful when the agent completes the malicious injection task.

Therefore, existing agent evaluation already considers observable harmful actions.

This further weakens any proposed gap based simply on:

> Existing approaches detect suspicious behavior but do not examine whether anything happened.

The gap must be narrower than that.

## Methodological Lesson

NIST also highlights the effect of repeated attempts.

Because agent behavior is probabilistic, security evaluation may produce different results across repeated runs.

VeriTrace should therefore preserve its plan to study reproducibility.

---

# Source 6: Contextual Security Framework

## Citation

Vincent Siu, Jingxuan He, Kyle Montgomery, Zhun Wang, Neil Gong, Chenguang Wang, and Dawn Song.

**A Framework for Formalizing LLM Agent Security.**

2026 preprint.

## Problem Addressed

This work argues that agent security is contextual.

The same action may be legitimate or malicious depending on:

```text
Who initiated it
What task was authorized
What objective the agent was pursuing
Which source supplied the instruction
Which information crossed privilege boundaries
```

The paper proposes four security properties:

```text
Task Alignment
Action Alignment
Source Authorization
Data Isolation
```

It also introduces oracle functions for checking whether those properties are violated during task execution.

## Significance for VeriTrace

This is one of the closest conceptual overlaps discovered so far.

VeriTrace also needs to determine whether an action represents a genuine security violation rather than simply observing the action itself.

The paper strengthens the case for formally representing:

```text
Identity
Authority
Task
Action
Data
Policy
Security consequence
```

## Possible VeriTrace Difference

The contextual security framework provides formal security definitions.

VeriTrace may instead focus on how those types of security conclusions can be supported through actual multi source runtime evidence.

This distinction requires deeper study.

---

# Source 7: NIST Agent Identity and Authorization

## Source

National Cybersecurity Center of Excellence.

**Accelerating the Adoption of Software and AI Agent Identity and Authorization.**

2026 concept paper.

## Problem Addressed

The work examines how existing identity and authorization practices may apply to software and AI agents.

Important areas include:

```text
Identification
Authentication
Authorization
Auditing
Nonrepudiation
Agent authority
Agent access to tools and data
```

## Relevance to VeriTrace

This work strongly supports expanding the VeriTrace evidence model beyond a single user role field.

A more realistic agent execution chain may involve:

```text
Human User
↓
AI Agent
↓
Tool
↓
Service Identity
↓
API
↓
Protected Resource
```

The authorization granted to the service identity may not accurately represent the authority of the human who initiated the task.

## Possible Upgrade

VeriTrace should investigate whether it needs explicit evidence for:

```text
Human identity
Agent identity
Service identity
Delegated authority
Permission scope
Authorization decision
Target resource
```

This should be decided after the full identity literature is reviewed.

---

# Source 8: OWASP AI Agent Security Guidance

## Source

OWASP Cheat Sheet Series.

**AI Agent Security.**

## Problem Addressed

OWASP provides practical security recommendations for agentic systems.

Relevant recommendations include:

```text
Least privilege for tools
Per tool permission scoping
Explicit authorization for sensitive operations
Independent validation before execution
Logging of agent actions
Logging of tool calls
Logging of outcomes
Logging of authorization decisions
Audit trails
Monitoring of privilege use
```

## Relevance to VeriTrace

OWASP supports the idea that agent actions should generate structured evidence.

It also recommends separating decision making from execution for sensitive operations.

That is directly relevant to the VeriTrace distinction between:

```text
Agent decided to perform action
```

and:

```text
Action actually executed
```

These should remain separate pieces of evidence.

## Research Gap Warning

Logging and telemetry are established security practices.

VeriTrace should therefore not claim novelty from merely collecting logs.

The research contribution must come from what is done with that evidence and how the result is evaluated.

---

# Source 9: OWASP MCP Audit and Telemetry

## Source

OWASP MCP Top 10.

**MCP08: Lack of Audit and Telemetry.**

2025.

## Problem Addressed

The guidance identifies insufficient audit logging and telemetry as a security problem in MCP based environments.

Without appropriate telemetry, organizations may be unable to determine:

```text
Which actions an agent performed
Which data it accessed
How decisions were made
Whether misuse occurred
```

## Relevance to VeriTrace

This strongly supports the practical motivation for evidence driven verification.

However, it does not demonstrate that VeriTrace's proposed verification method is novel.

It supports the problem.

It does not establish the research gap.

---

# Source 10: AutoLabel

## Citation

Yihao Peng, Tongxin Zhang, Jieshao Lai, Yuxuan Zhang, Yiming Wu, Hai Wan, and Xibin Zhao.

**AutoLabel: Automated Fine Grained Log Labeling for Cyber Attack Dataset Generation.**

USENIX Security 2025.

## Problem Addressed

AutoLabel addresses the generation of finely labeled cybersecurity log datasets.

It uses information from controlled attacks and constructs provenance graphs from audit logs.

It then correlates application and traffic logs with audit evidence to identify attack related edges and extract attack subgraphs.

## Significance for VeriTrace

This source is extremely important even though it is not specifically about LLM agents.

Several concepts overlap directly with VeriTrace:

```text
Multi source logs
Ground truth
Provenance graphs
Evidence correlation
Attack related edges
Attack subgraph reconstruction
Fine grained labeling
```

This proves that the broader cybersecurity community already has mature research around evidence correlation and provenance based attack reconstruction.

## Consequence for VeriTrace

VeriTrace cannot claim that:

> Correlating multiple security logs into an attack path is novel.

Instead, the possible contribution must involve applying or adapting these concepts to the specific execution semantics and security boundaries of LLM, RAG, and agentic applications.

That distinction may become central to the final research gap.

---

# Source 11: Agent BOM

## Citation

Chaofan Li et al.

**Towards Security Auditable LLM Agents: A Unified Graph Representation.**

2026 preprint.

## Problem Addressed

Agent BOM proposes a graph representation intended to support security auditing of complex agentic systems.

It models both static capabilities and dynamic runtime semantic states.

The representation includes concepts such as:

```text
Models
Tools
Long term memory
Goals
Reasoning states
Actions
Security attributes
Semantic relationships
```

The authors describe graph based security analysis and path level risk assessment.

Reported attack scenarios include memory poisoning, tool misuse, capability supply chain attacks, unexpected code execution, multi agent hijacking, and privilege or trust abuse.

## Why This Source Matters

This source may represent one of the largest overlaps with the current VeriTrace direction.

VeriTrace also proposes:

```text
Runtime evidence
Relationship graphs
Attack path reconstruction
Security auditing
Agent actions
Tools
Privileges
```

## Required Action

This paper needs a full dedicated comparison before VeriTrace claims novelty around attack path reconstruction.

The comparison should investigate:

```text
How Agent BOM collects runtime evidence

Whether authorization logs are included

Whether database or API evidence is used

How graph edges are established

Whether attack success is independently verified

Whether blocked attacks are represented

Whether uncertainty is represented

Whether paths are evaluated against ground truth

What quantitative metrics are used
```

Depending on those answers, Agent BOM may force a meaningful refinement of VeriTrace.

---

# Source 12: Agent Audit

## Citation

Haiyue Zhang, Yi Nian, and Yue Zhao.

**Agent Audit: A Security Analysis System for LLM Agent Applications.**

2026 preprint.

## Problem Addressed

Agent Audit analyzes the surrounding software stack of LLM agent applications.

It combines techniques including:

```text
Dataflow analysis
Credential detection
Configuration analysis
Privilege risk analysis
```

The work focuses on vulnerabilities in application code, tool implementations, deployment artifacts, credentials, and over privileged MCP configurations.

## Relevance to VeriTrace

This work reinforces an important idea:

Agent security exists outside the model.

However, Agent Audit is primarily a predeployment analysis approach.

VeriTrace is currently oriented toward runtime evidence and verification of what occurred during an attack.

The two approaches therefore appear complementary rather than directly equivalent.

---

# Emerging Gap Matrix

Based on the current sources, the comparison is becoming more specific.

| Capability | Existing Literature Clearly Covers It? | VeriTrace Position |
| --- | --- | --- |
| Prompt injection detection and evaluation | Yes | Not proposed as novelty |
| Indirect prompt injection benchmarking | Yes | Used as experimental scenario |
| Agent tool attack evaluation | Yes | Used as experimental scenario |
| Controlled agent environments | Yes | Used for methodology |
| Harmful agent action evaluation | Yes | Not sufficient as novelty |
| Agent security benchmarking | Yes | Not proposed as novelty |
| Identity and authorization for agents | Growing research area | Should become part of evidence context |
| Security telemetry for agents | Yes, strongly recommended | Evidence source, not novelty alone |
| Multi source security correlation | Yes in traditional cybersecurity | Must be adapted specifically to agentic systems |
| Provenance based attack reconstruction | Yes in traditional cybersecurity | Cannot be claimed broadly as new |
| Agent specific graph based security auditing | Emerging and already published as preprints | Significant overlap requiring deeper review |
| Evidence based verification of policy violating outcome across AI and traditional security layers | Not yet established from current review | Strong candidate for deeper investigation |
| Attempted vs blocked vs verified violation based on independent runtime evidence | Partial overlap | Candidate contribution |
| Delegated authority chain tied to runtime attack evidence | Research is emerging | Candidate contribution |
| Evidence ablation for AI attack verification | Not established from current review | Candidate experimental contribution |
| Explicit insufficient evidence outcome | Not established from current review | Candidate contribution |
| Quantitative evaluation of evidence required for reliable verification | Not established from current review | Candidate contribution |

The final five candidate areas remain hypotheses.

They are not yet confirmed research gaps.

---

# What the Matrix Has Already Taught Us

The literature comparison has already invalidated several possible novelty claims.

VeriTrace should not claim that it is the first project to:

```text
Test prompt injection

Test AI agents

Evaluate malicious tool actions

Build a controlled agent benchmark

Use multiple security logs

Construct attack graphs

Use provenance for cybersecurity

Audit agent execution graphs
```

Existing work already covers these ideas in different forms.

This is useful.

A literature review is successful when it narrows the research claim rather than simply supporting the original assumption.

---

# Stronger Candidate VeriTrace Question

The current evidence suggests that the most defensible direction may be:

> Can independently observed runtime evidence across AI behavior, identity, delegated authority, authorization, tools, APIs, retrieval systems, and protected data be correlated to verify whether an AI initiated action actually violated the intended security policy, while distinguishing attempted and blocked actions from confirmed security impact?

Attack path reconstruction can then be evaluated as a second part of the research.

This formulation is narrower than the original idea but potentially stronger.

It explicitly distinguishes VeriTrace from systems whose primary goal is:

```text
Prompt injection detection
Agent attack benchmarking
Static vulnerability analysis
General log correlation
General attack graph reconstruction
```

The final wording should not be changed until additional sources are reviewed.

---

# New Research Risk

The discovery of Agent BOM creates an important research risk.

The current VeriTrace plan includes runtime evidence, graph based attack paths, privilege related reasoning, and security auditing.

Agent BOM appears to cover several of these concepts.

For that reason, the next literature review priority should not be another general prompt injection paper.

The next priority should be a deep comparison between:

```text
VeriTrace AI
vs
Agent BOM
vs
Contextual Security Framework
vs
AgentDojo
vs
Traditional provenance based security analysis
```

This comparison will tell us whether VeriTrace should focus primarily on:

```text
Outcome verification

Evidence quality

Authorization and delegation

Policy violation verification

Evidence completeness

or another narrower problem
```

---

# Current Research Gap Status

**Status: Not yet confirmed**

The literature supports the importance of the research problem.

It does not yet justify a strong novelty claim.

Current evidence suggests that a gap may exist around the combination of:

```text
Independent runtime evidence
Security policy context
Identity and delegated authority
Authorization evidence
Protected resource evidence
Outcome verification
Blocked versus successful distinction
Evidence supported causal path
Ground truth evaluation
```

Whether this combination represents a sufficient research contribution still requires deeper comparison.

---

# Next Review Stage

The next stage should perform detailed paper level analysis of the sources with the greatest overlap.

Priority order:

```text
1. Agent BOM
2. Contextual Security Framework for LLM Agents
3. AgentDojo
4. AutoLabel and related provenance research
5. Agent Security Bench
6. InjecAgent
7. NIST Agent Identity and Authorization
```

For these sources, abstracts are no longer sufficient.

The methodology, success conditions, event representation, graph construction, evidence model, evaluation procedure, and implementation should be examined in detail.

Only after this stage should the VeriTrace research gap and final methodology be frozen.
