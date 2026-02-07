#!/usr/bin/env bash
set -euo pipefail

# Ensure host-side directories exist for bind mounts.
mkdir -p "${HOME}/.config" \
  "${HOME}/.claude" \
  "${HOME}/.codex" \
  "${HOME}/.cursor" \
  "${HOME}/.npm" \
  "${HOME}/.cache/pip" \
  "${HOME}/.cache/uv"

# Ensure gitconfig exists to avoid docker bind-mount failures.
if [ ! -f "${HOME}/.gitconfig" ]; then
  touch "${HOME}/.gitconfig"
fi
