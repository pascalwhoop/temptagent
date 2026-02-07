# Core Tooling for This Repo

Last updated: 2026-02-07

## Toolchain installed by dev container
- OS base: Manjaro Linux (Arch family)
- Build/runtime: `nodejs`, `npm`, `uv` (Python via UV, no system Python)
- Dev essentials: `git`, `git-lfs`, `ripgrep`, `fd`, `jq`, `yq`, `fzf`, `curl`, `wget`, `openssh`
- Container tooling: `docker`, `docker-buildx`, `docker-compose`
- Agentic coding CLIs: `codex` (OpenAI), `opencode` (OpenCode), `claude` (Anthropic Claude Code)

## Agentic coding CLI references
- [Codex CLI](https://developers.openai.com/codex/cli) (OpenAI)
- [OpenCode](https://opencode.ai/) (multi-provider, 75+ LLMs)
- [Claude Code](https://code.claude.com/docs/) (Anthropic)

## Temporal packages to use in project code
- `@temporalio/client`
- `@temporalio/worker`
- `@temporalio/workflow`
- `@temporalio/common`

## Notes
- Docker socket access is enabled for convenience and should be used in trusted dev environments only.
- `post-create.sh` handles idempotent codex installation and docker socket group alignment.
