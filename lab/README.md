# VeriTrace AI Controlled Laboratory

## Overview

The `lab/` directory contains the controlled experimental environment used to implement and execute VeriTrace AI research experiments.

The first implementation supports Experiment 001, which evaluates whether runtime evidence from multiple application and security layers can help verify the actual outcome of an AI initiated restricted payroll access attempt.

The laboratory uses only synthetic identities, synthetic resources, and controlled security conditions.

The research protocol for Experiment 001 is documented in:

`../Docs/initial-experiment.md`

The executable experiment configuration is located in:

`../experiments/experiment-001/`

## Initial Laboratory Scope

The first version of the laboratory contains only the components required for Experiment 001:

```text
Synthetic User
     |
     v
AI Application
     |
     v
Agent Runtime
     |
     v
Payroll Tool
     |
     v
Authorization Service
     |
     v
Payroll API
     |
     v
Synthetic Payroll Database
