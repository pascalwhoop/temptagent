# Milestones

Last updated: 2026-02-07

## M0 - Project Operating System
Exit criteria:
- `AGENTS.md` operating protocol exists.
- `docs/`, `control/`, and `schemas/` scaffolding exists.
- Backlog and package templates are usable across sessions.

## M1 - Orchestration Skeleton
Exit criteria:
- Temporal project/package workflows compile and run in local dev mode.
- Child workflow scheduling for DAG dependencies works.

## M2 - Harness + Worker
Exit criteria:
- Worktree and sandbox activities work end-to-end.
- Codex backend adapter can execute a package attempt.
- Commit-by-harness path implemented.

## M3 - Judge + Critic Loop
Exit criteria:
- Deterministic judge reports are generated and enforced.
- Critic report schema + decision policy integrated.
- Retry/escalation flow is operational.

## M4 - UI/API + Demo
Exit criteria:
- Basic project/package status UI/API exists.
- Manual 2-task demo flow passes with one forced retry.
