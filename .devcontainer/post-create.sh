#!/usr/bin/env bash
set -euo pipefail

echo "[post-create] Bootstrapping dev container tools"

if command -v corepack >/dev/null 2>&1; then
  corepack enable || true
fi

# Ensure codex CLI is present (idempotent)
if ! command -v codex >/dev/null 2>&1; then
  npm install -g @openai/codex
fi

# Match docker socket group for non-root docker CLI access.
if [ -S /var/run/docker.sock ]; then
  if stat -c '%g' /var/run/docker.sock >/dev/null 2>&1; then
    SOCK_GID="$(stat -c '%g' /var/run/docker.sock)"
  else
    SOCK_GID="$(stat -f '%g' /var/run/docker.sock)"
  fi

  if ! getent group docker-host >/dev/null 2>&1; then
    sudo groupadd -g "${SOCK_GID}" docker-host || true
  fi

  sudo usermod -aG docker-host "${USER}" || true
fi

echo "[post-create] Done. You may need to reopen the container once for group changes to take effect."
