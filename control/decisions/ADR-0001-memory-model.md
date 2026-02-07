# ADR-0001: Thin AGENTS + File-Backed Control Plane

Date: 2026-02-07
Status: accepted

## Context
The project must run across multiple Codex sessions without losing operational state or overloading prompt context.

## Decision
Use a thin `AGENTS.md` for startup protocol and invariant rules, and move detailed content into `docs/`, `control/`, and `schemas/`.

## Consequences
- Better context discipline and lower session rehydration cost.
- Stronger continuity across sessions.
- Requires consistent updates to backlog/package/session files.
