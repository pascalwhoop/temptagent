# temptagent

## Run the agent

Inside the dev container (recommended), run the supervisor with the backend you want:

Claude Code:
```bash
python3 scripts/agent_supervisor.py --backend claude --max-iterations 20
```

Codex:
```bash
python3 scripts/agent_supervisor.py --backend codex --max-iterations 20
```

Time-boxed run:
```bash
python3 scripts/agent_supervisor.py --backend claude --max-duration 2h
```

Test mode (ignores backlog/packages):
```bash
python3 scripts/agent_supervisor.py --backend claude --test-iterations 3 --test-prompt "Append the word hello to a file named world in the repo root. Create the file if missing. Do not edit any other files."
```

Pause/stop control:
```bash
touch control/loop/PAUSE
# supervisor waits until the pause file is removed
rm control/loop/PAUSE

touch control/loop/STOP
# supervisor exits after the current loop finishes
```

## How it works

- The supervisor reads `control/backlog.yaml` and runs the next unblocked package.
- Each run writes logs under `control/loop/runs/` and tracks attempts in `control/loop/state.json`.
- Claude runs in bypass-permissions mode and writes its state under `.claude/` in this repo.
- Codex runs with sandbox `workspace-write` by default.
- Pause/stop paths can be customized with `--pause-file` and `--stop-file`.

## Dev container

Open the repo in VS Code and choose "Reopen in Container". This repo includes `.devcontainer/` with bind mounts for host auth/config and tool caches.
