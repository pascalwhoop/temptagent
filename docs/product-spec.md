# Product Specification

Last updated: 2026-02-07

## Goal
Build a local, Temporal-orchestrated multi-agent software development system that:
- Decomposes project goals into a DAG of work packages.
- Executes each package in an isolated worktree sandbox.
- Uses a deterministic judge and evidence-based LLM critic to reduce aggregate error.
- Supports both greenfield work and iterative improvements on existing repos (including self-improvement).

## V1 Scope
- Temporal workflows: `ProjectWorkflow` and `WorkPackageWorkflow`.
- Codex backend adapter (single backend in v1).
- Rootless container sandbox per package attempt.
- Deterministic judge gates.
- LLM critic with structured findings and evidence.
- Basic local UI/API for status, logs, and human intervention.

## Non-Goals (V1)
- Fully autonomous production operation.
- Multi-host distributed execution.
- Zero-trust hostile-code sandboxing.

## Core Reliability Principle
Compositional failure requires layered control:
- Worker writes code.
- Judge catches deterministic failures.
- Critic catches residual risk with evidence and alternatives.
- Escalate to human when confidence is low or retries exhausted.

## Primary User Flows
1. User submits project spec + repo path.
2. Planner produces package DAG and human confirms.
3. System executes packages with dependency-aware scheduling.
4. Each package loops worker/judge/critic until pass or escalation.
5. Successful package changes integrate into integration branch.
6. User monitors and intervenes only when required.
