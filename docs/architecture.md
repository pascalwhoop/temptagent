# Architecture

Last updated: 2026-02-07

## Modules
- API/UI: create projects, inspect status, intervene.
- Planner: converts spec + repo state into package DAG.
- Temporal Orchestrator: durable project and package workflows.
- Harness Activities: worktrees, sandbox, agent runs, commit-by-harness.
- Judge: deterministic checks.
- Critic: evidence-based quality review.
- Artifact Store: logs, diffs, reports.
- Policy Engine: scope rules, retries, concurrency, escalation policy.

## Workflow Topology
- Project level: DAG only, no cycles.
- Package level: bounded retry loop between worker and judge/critic.

## Package Attempt Lifecycle
1. Create isolated worktree.
2. Prepare sandbox.
3. Invoke worker backend.
4. Enforce allowed paths and git hygiene.
5. Commit by harness.
6. Run judge.
7. Run critic.
8. Pass, retry, or escalate.

## Data Contracts
- Package spec and acceptance criteria are structured.
- Judge report is structured and deterministic.
- Critic report includes severity, confidence, evidence, and alternative.

## Control Parameters (Initial)
- Max concurrent packages: 8
- Max package attempts: 5
- Retry policy: package-level logic, not infrastructure retry logic
