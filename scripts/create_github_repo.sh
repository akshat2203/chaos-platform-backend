#!/usr/bin/env bash
# Create a GitHub repo from this directory and push main.
# Prerequisites:
#   1. export PATH="$HOME/.local/bin:$PATH"  (if gh was installed to ~/.local/bin)
#   2. gh auth login   # one-time; or: echo YOUR_PAT | gh auth login --with-token
#
# Usage:
#   ./scripts/create_github_repo.sh [repo-name] [public|private]
#
# Default repo name: chaos-platform-backend

set -euo pipefail
REPO_NAME="${1:-chaos-platform-backend}"
VISIBILITY="${2:-public}"

if ! command -v gh >/dev/null 2>&1; then
  echo "Install GitHub CLI: https://cli.github.com/ or add ~/.local/bin to PATH"
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Not logged in. Run: gh auth login"
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if git remote get-url origin >/dev/null 2>&1; then
  echo "Remote 'origin' already exists:"
  git remote -v
  echo "Push with: git push -u origin main"
  exit 0
fi

echo "Creating github.com/$(gh api user -q .login)/${REPO_NAME} (${VISIBILITY})..."
if [[ "$VISIBILITY" == "private" ]]; then
  gh repo create "$REPO_NAME" --private --source=. --remote=origin --push
else
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
fi

echo "Done. Open: $(gh repo view --json url -q .url)"
