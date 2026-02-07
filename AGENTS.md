# AGENTS.md

## Purpose
This file is the bootstrap memory and operating protocol for Codex sessions in this repo.
Keep this file short and stable. Put detailed project content in `docs/` and execution state in `control/`.

## Session Startup Protocol
At the start of every session:
1. Read `/Users/pascal/Code/business/temptagent/AGENTS.md`.
2. Read `/Users/pascal/Code/business/temptagent/control/backlog.yaml`.
3. Read the most recent file in `/Users/pascal/Code/business/temptagent/control/sessions/`.
4. Read the active package(s) in `/Users/pascal/Code/business/temptagent/control/packages/`.
5. Read only the specific docs needed from `/Users/pascal/Code/business/temptagent/docs/`.

## Execution Protocol
1. Pick the highest-priority unblocked package from `control/backlog.yaml`.
2. Validate scope and allowed paths from the package file.
3. Implement only that package.
4. Run listed checks and capture evidence.
5. Update package status and `control/backlog.yaml`.
6. Write a session handoff note in `control/sessions/YYYY-MM-DD.md`.
7. Commit your work as a commit message, keep the message minimalist, we have the handoff notes already

## What Goes Where
### Keep in `AGENTS.md`
- Session startup order.
- Context-budget rules.
- File ownership and update protocol.
- Non-negotiable quality rules.

### Keep in `docs/`
- Product specification.
- Architecture and component contracts.
- Milestones and release criteria.

### Keep in `control/`
- Backlog and package state.
- Work package definitions and acceptance criteria.
- Session handoff notes.
- Architectural decisions (ADRs).

### Keep in `schemas/`
- Machine-readable schemas for package plans and reports.

## What Must Not Go in `AGENTS.md`
- Long specs, transcripts, logs, or code snippets.
- Per-package details and acceptance criteria.
- Session-by-session history.
- Generated artifacts or test output.

## Context Budget Rules
- Load minimum required files only.
- Prefer package file + one relevant doc over bulk reading all docs.
- Summarize previous session notes; do not paste full logs into context.

## Quality Rules
- No criticism without evidence.
- Every critique must include a concrete better alternative.
- Judge is deterministic gate (tests/lint/type/build/assertions).
- Critic is risk-reduction gate and must return structured findings.

## Update Rules
- Update this file only when operating protocol changes.
- Do not update this file for normal feature work.
