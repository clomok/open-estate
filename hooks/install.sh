#!/usr/bin/env bash
# Install the tracked git hooks into this clone's .git/hooks. Idempotent.
# Git runs .git/hooks (untracked), so run this once after every fresh clone.
# Only pre-commit is managed here; any other hook already in .git/hooks
# (a pre-push, say) is left as it is.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1
HOOKS="$(git -C "$ROOT" rev-parse --git-common-dir)/hooks"
case "$HOOKS" in /*) ;; *) HOOKS="$ROOT/$HOOKS" ;; esac
cp "$ROOT/hooks/pre-commit" "$HOOKS/pre-commit" && chmod +x "$HOOKS/pre-commit"
echo "installed hooks/pre-commit → $HOOKS/pre-commit"
