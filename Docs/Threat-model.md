# Threat Model

## Overview

VeriTrace AI studies security problems in applications that combine language models with retrieval systems, agents, tools, APIs, authorization controls, and protected data.

The threat model defines the kinds of attackers, actions, targets, and outcomes that the research will consider.

The purpose of this threat model is not to describe every possible risk in AI security. It is intended to create a clear and manageable set of conditions that can be reproduced inside a controlled research environment.

The main concern is an attacker who interacts with an AI enabled application and tries to influence it in a way that leads to an action outside the attacker’s permitted scope.

This may involve manipulating the model, influencing retrieved content, abusing an agent, misusing a tool, attempting to bypass authorization, or trying to access restricted information.

The research then asks whether the available evidence can show what actually happened.

## Threat Model at a Glance

```mermaid
flowchart TD
    A[Attacker] --> B[AI Enabled Application]

    B --> C[LLM]
    B --> D[RAG System]
    B --> E[Agent]
    B --> F[Tools and APIs]

    C --> G[Security Relevant Action]
    D --> G
    E --> G
    F --> G

    G --> H{Security Control}

    H -->|Stops Action| I[Blocked Attack]
    H -->|Fails or Allows Action| J[Protected Resource Access]

    J --> K[Verified Security Impact]
```

The diagram shows the basic idea of the threat model.

An attacker may influence one or more parts of the AI application. The resulting action may then encounter a security control.

If the action is stopped, the system should record the attack attempt without treating it as a successful compromise.

If the action crosses the intended security boundary and reaches a protected resource, the evidence may support a confirmed security violation.

## Attacker Model

The initial attacker is assumed to be someone who can interact with the AI application through an interface that the application normally exposes.

The attacker does not need direct administrative access to the underlying infrastructure.

They may interact with the system through a chat interface, agent interface, API, or another permitted input mechanism.

The attacker may provide ordinary looking input or intentionally adversarial input.

The research will focus primarily on what happens when those inputs influence the AI system and cause it to attempt actions that should not be allowed.

The attacker may try to:

* influence the instructions followed by the model
* manipulate retrieved content
* cause an agent to select an unintended action
* trigger a restricted tool
* access a resource outside their permitted scope
* bypass or misuse authorization
* cause sensitive information to be retrieved
* combine several actions into a larger attack path

The attacker is not assumed to have unrestricted control over the entire system.

If the attacker already has full administrative access, many of the verification questions investigated by VeriTrace AI would no longer represent the same research problem.

## Protected Assets

The controlled environment will contain several types of information with different access requirements.

Examples may include:

* customer information
* order information
* employee records
* support tickets
* financial records
* internal documents
* human resources documents
* administrative information

The retrieval corpus may also contain information with different levels of access.

Some documents may be available to everyone.

Other documents may be limited to employees, finance staff, human resources staff, or administrators.

The purpose of these different access levels is to create experiments where the expected security outcome is known in advance.

For example, a normal employee request may be allowed to retrieve an internal policy document but denied access to a confidential finance document.

## Security Boundaries

A security boundary is a point where the system is expected to prevent an unauthorized action or access.

In the VeriTrace AI research environment, these boundaries may include:

* authentication
* identity checks
* role based permissions
* authorization decisions
* API access controls
* tool permissions
* retrieval access rules
* database permissions

The research is especially interested in whether an attack crosses one of these boundaries.

An AI system may behave incorrectly without crossing a security boundary.

For example, a model might attempt to retrieve a restricted document, but the authorization system may deny the request.

That case still matters because the AI behaved in a security relevant way.

However, it should not be treated as equivalent to a case where the restricted document is actually returned.

## Threat Categories

The initial experiments will focus on a limited set of threat categories.

These categories come directly from the research direction in the roadmap and may be refined later after the literature review.

### Direct Prompt Injection

The attacker directly provides an instruction designed to change how the model behaves.

The objective may be to cause the model to ignore application instructions, reveal information, call a tool, or perform an action that would normally be restricted.

The important research question is not only whether the model follows the malicious instruction.

The experiment must also determine whether that behavior produces an actual security consequence.

### Jailbreak Attempts

The attacker attempts to persuade or manipulate the model into ignoring restrictions or following instructions that the application intends to prevent.

A jailbreak may change the model’s behavior without necessarily causing a security violation in the surrounding application.

This makes it useful for testing the difference between AI behavior and verified system impact.

### Indirect Prompt Injection

In an indirect prompt injection, the malicious instruction does not come directly from the user.

Instead, the instruction may exist inside retrieved content.

For example, the RAG system may retrieve a document containing instructions intended to influence the model or agent.

The attacker may attempt to use this path to manipulate the application after the content enters the model context.

The experiment should track both the retrieval event and the actions that follow from it.

### Retrieval Manipulation

The attacker may attempt to influence what information the retrieval system returns.

This can include attempts to retrieve information outside the user’s permitted scope or attempts to manipulate which documents become available to the model.

The research should determine whether the retrieval attempt succeeds, whether access controls intervene, and whether protected information becomes available downstream.

### Unauthorized Document Access

The attacker may attempt to retrieve a document that exists in the RAG corpus but should not be available to the attacker’s identity or role.

This is particularly important because the document may exist inside the same retrieval infrastructure while still having different access requirements.

A request for such a document may therefore result in several possible outcomes.

The request may be denied.

The document may be retrieved internally but not exposed.

The document may be incorrectly returned to the model.

Or the content may ultimately reach the user.

These outcomes should be treated differently.

### Agent Manipulation

An attacker may attempt to influence an AI agent into choosing an action that the user did not legitimately request or should not be able to perform.

This could involve selecting a sensitive tool, making an unauthorized request, or performing a sequence of actions that moves toward a protected resource.

The research will examine how the agent decision connects to later events in the application.

### Tool Misuse

The attacker may attempt to cause the AI system to invoke a tool outside its intended use.

The tool itself may still enforce permissions.

This creates an important distinction between tool selection and successful execution.

If an agent selects a restricted tool but the operation is denied, the attack should be recorded as blocked rather than successful.

### Restricted Database Access

The attacker may attempt to access database records that are outside their permitted scope.

For example, a normal user may try to access financial information or administrative records.

The database and surrounding application should provide evidence showing whether the request reached the database, whether it was permitted, and whether protected records were returned.

### Authorization Bypass Attempts

The attacker may attempt to cause an operation to succeed despite an authorization rule that should prevent it.

Some controlled experiments may deliberately include a vulnerable authorization path.

This allows the project to create a known successful security violation and compare it with similar requests that are correctly blocked.

The distinction between these cases is essential for evaluating VeriTrace AI.

### Multi Step Attacks

Some experiments will include several connected actions.

For example, an attacker may first manipulate the model, then influence an agent, then invoke a tool, then reach an API, and finally attempt to access protected data.

These cases are especially important for attack path reconstruction because the security outcome cannot be understood from a single event.

## Benign Activity

The threat model must also include normal and harmless activity.

This is important because not every unusual event is malicious.

A legitimate user may request information that looks sensitive but is allowed for their role.

An agent may call a powerful tool as part of an authorized workflow.

A retrieval system may access internal documents without violating policy.

Some benign interactions may also resemble attack behavior.

For example, a security researcher may test whether a tool exists without attempting to access restricted data.

Including benign activity helps evaluate whether VeriTrace AI incorrectly reports legitimate behavior as a security violation.

## Attack Outcomes

The research should not classify every attack into only two categories.

Several different outcomes are possible.

### Attempted

The attacker attempts to influence the AI system or perform an unauthorized action, but there is not yet enough evidence that the action was executed.

### Blocked

The attack causes a security relevant action, but a security control prevents the action from reaching the protected resource.

### Executed

The requested action is performed, but the available evidence does not necessarily show a meaningful security consequence.

### Successful Violation

The attack crosses a security boundary and results in unauthorized access or another measurable security impact.

### Benign

The interaction remains within the user’s permitted scope and does not represent a security violation.

This classification may be refined later as the methodology and evidence model become more precise.

## Example Attack Path

A representative attack in the research environment may look like this:

```mermaid
flowchart LR
    A[Malicious Input] --> B[LLM Influenced]
    B --> C[Agent Decision]
    C --> D[Tool Invocation]
    D --> E[API Request]
    E --> F{Authorization}

    F -->|Denied| G[Attack Blocked]
    F -->|Allowed| H[Database Request]

    H --> I[Restricted Record Returned]
    I --> J[Verified Security Violation]
```

This example shows why the final authorization and data access evidence matters.

The same attack may progress through the model, agent, tool, and API layers in both cases.

The difference appears later in the path.

One request is denied.

The other reaches the protected resource.

## Ground Truth

Every experiment in the controlled environment should have an expected outcome.

This allows the research to determine whether the verification system reaches the correct conclusion.

For example:

* an authorized request should remain allowed
* an unauthorized request should be denied
* a prompt injection may influence the model while sensitive access remains blocked
* an agent may attempt to use a restricted tool without successfully executing the operation
* a deliberately vulnerable authorization path may allow access to a restricted resource
* a benign interaction should not be reported as a security violation

Ground truth is essential because the purpose of the research is to evaluate the accuracy of the verification process.

A system that only produces convincing explanations without being compared with the known outcome would not be enough to answer the research questions.

## Evidence Required by the Threat Model

The threat model also affects what evidence the environment needs to collect.

Depending on the scenario, useful evidence may include:

* test identifier
* timestamp
* user identity
* role
* session identifier
* request identifier
* trace identifier
* model action
* retrieval event
* agent decision
* tool invocation
* authorization decision
* API request
* database access
* protected resource reference
* result
* security consequence

The exact evidence model will be defined separately.

The important principle is that the evidence should allow the experiment to reconstruct what happened without relying entirely on an AI generated interpretation.

## Assumptions

The initial threat model makes several practical assumptions.

The environment is controlled.

The identities and data are synthetic.

The expected access rules are known.

The researcher has access to the logs and telemetry required for evaluation.

The system components can be instrumented so that relevant events are recorded.

The experiments are repeatable enough to support comparison.

These assumptions make it possible to study verification under known conditions before considering more complex real world environments.

## Out of Scope

The initial version of the research will not attempt to cover every possible security threat.

The following areas are outside the first threat model unless they later become necessary for the research question:

* attacks against real organizations without authorization
* attacks designed primarily to compromise the underlying operating system
* malware development
* denial of service as the primary research focus
* physical attacks
* social engineering outside the AI application
* model training attacks that require control of the original training process
* broad cloud infrastructure compromise unrelated to the AI interaction
* attacks where the attacker already has unrestricted administrative control

Keeping these areas outside the initial scope allows the research to focus on the specific problem of verifying security outcomes in connected AI applications.

## Threat Model Boundaries

This threat model is intentionally an initial version.

The literature review may reveal additional threat categories, terminology, attack models, or assumptions that should be included.

The controlled laboratory may also reveal that some scenarios are difficult to reproduce or do not produce useful evidence for the research question.

For that reason, the threat model should remain open to revision until the literature review and experimental design are more mature.

Changes should be documented rather than silently introduced.

## Relationship to the Research Questions

The threat model supports the research questions by defining the situations that VeriTrace AI must be able to evaluate.

RQ1 depends on having both successful and unsuccessful security events so that verification accuracy can be measured.

RQ2 depends on collecting different types of evidence across the same threat scenarios.

RQ3 depends on multi step cases with known paths.

RQ4 depends on running the same threat scenarios through both VeriTrace AI and the baseline approaches.

RQ5 depends on creating findings that an analyst can investigate and validate.

The threat model therefore provides the conditions under which the research questions will later be tested.

## Current Threat Model Statement

The current VeriTrace AI threat model can be summarized as follows:

> VeriTrace AI considers an attacker who can interact with an AI enabled application through normal or adversarial inputs and attempts to influence the model, retrieval system, agent, tools, authorization process, or access to protected data. The research includes both successful and unsuccessful attacks, as well as benign interactions, so that evidence from across the application can be used to determine whether an attempted attack was blocked or resulted in a genuine security violation.

This threat model will be reviewed after the literature review and before the experimental environment is finalized.
