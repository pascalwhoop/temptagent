#!/usr/bin/env bash
set -euo pipefail

# Ensure host-side directories exist for bind mounts.
mkdir -p "${HOME}/.claude" \
  "${HOME}/.codex" \
  "${HOME}/.cursor" \
  "${HOME}/.npm" \
  "${HOME}/.cache/pip" \
  "${HOME}/.cache/uv"
