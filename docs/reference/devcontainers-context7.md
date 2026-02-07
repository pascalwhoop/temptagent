# Dev Containers Reference (Context7)

Last updated: 2026-02-07
Primary source: `/devcontainers/spec` via Context7.

## Key devcontainer.json fields for this project
- `build.dockerfile`: Build from a project Dockerfile.
- `workspaceMount` and `workspaceFolder`: Define how the local repo is mounted into the container.
- `runArgs`: Runtime arguments, including mount/capability flags.
- `mounts`: Additional persistent volumes for caches.
- `remoteUser`/`containerUser`: Which user tools run as.
- `postCreateCommand`: One-time container bootstrap command.

## Minimal pattern
```json
{
  "build": { "dockerfile": "Dockerfile", "context": ".." },
  "workspaceMount": "source=${localWorkspaceFolder},target=/workspace,type=bind,consistency=cached",
  "workspaceFolder": "/workspace",
  "postCreateCommand": "npm install"
}
```

## Notes applied in this repo
- We use Dockerfile-based build (not pre-built image).
- We bind-mount the workspace and Docker socket for Docker CLI access.
- We keep package caches in named volumes to speed rebuilds.
- CLI build/test: `make -f .devcontainer/Makefile build` (or `cd .devcontainer && make build`). Uses `npx @devcontainers/cli`—no global install.

## Source links
- [Dev Container JSON reference](https://github.com/devcontainers/spec/blob/main/docs/specs/devcontainerjson-reference.md)
- [Context7 library: /devcontainers/spec](https://context7.com/devcontainers/spec)
