#!/usr/bin/env bash
set -euo pipefail

echo "[post-create] Bootstrapping dev container tools"

# corepack: Node's package manager manager (pnpm, yarn). Enable so pnpm/yarn work without manual install.
if command -v corepack >/dev/null 2>&1; then
  corepack enable || true
fi

# Match docker socket group for non-root docker CLI access.
if [ -S /var/run/docker.sock ]; then
  if stat -c '%g' /var/run/docker.sock >/dev/null 2>&1; then
    SOCK_GID="$(stat -c '%g' /var/run/docker.sock)"
  else
    SOCK_GID="$(stat -f '%g' /var/run/docker.sock)"
  fi

  if [ "${SOCK_GID}" != "0" ] && ! getent group docker-host >/dev/null 2>&1; then
    sudo groupadd -g "${SOCK_GID}" docker-host || true
  fi

  TARGET_USER="${USER:-dev}"
  if getent group docker-host >/dev/null 2>&1; then
    sudo usermod -aG docker-host "${TARGET_USER}" || true
  fi
fi

echo "[post-create] Done. You may need to reopen the container once for group changes to take effect."
