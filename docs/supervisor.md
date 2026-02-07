# Agent Supervisor (Outer Loop)

Last updated: 2026-02-07

## Purpose
Run coding agents repeatedly across work packages so execution can continue autonomously across sessions.

## Script
`/Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py`

## Supported Backends
- `codex` (Codex CLI)
- `claude` (Anthropic Claude Code CLI)

## What It Does
1. Reads `/Users/pascal/Code/business/temptagent/control/backlog.yaml`.
2. Selects the next unblocked package (`todo` or `in_progress` with deps satisfied).
3. Invokes the selected agent backend non-interactively for that package.
4. Persists per-attempt logs in `/Users/pascal/Code/business/temptagent/control/loop/runs/`.
5. Tracks attempts in `/Users/pascal/Code/business/temptagent/control/loop/state.json`.
6. Marks package `blocked` in backlog if retry cap is exceeded.

## Usage
Dry-run package selection:
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --dry-run
```

Run loop with Codex:
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --backend codex --max-iterations 20
```

Run loop with Claude Code:
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --backend claude --max-iterations 20
```

Run with duration cap:
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --backend claude --max-duration 2h
```

Test mode (ignores backlog/packages):
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --backend claude --test-iterations 3 --test-prompt "Append 'hello' to file world in repo root"
```

Pause/stop control:
```bash
touch /Users/pascal/Code/business/temptagent/control/loop/PAUSE
# supervisor waits until the pause file is removed
rm /Users/pascal/Code/business/temptagent/control/loop/PAUSE

touch /Users/pascal/Code/business/temptagent/control/loop/STOP
# supervisor exits after the current loop finishes
```

Optional model override:
```bash
python3 /Users/pascal/Code/business/temptagent/scripts/agent_supervisor.py --repo /Users/pascal/Code/business/temptagent --backend claude --model claude-3-5-sonnet-latest
```

## Notes
- `--sandbox` applies only to Codex backend.
- For Claude Code, this script assumes the CLI is installed as `claude` and available in PATH.
- Pause/stop paths can be customized with `--pause-file` and `--stop-file`.
