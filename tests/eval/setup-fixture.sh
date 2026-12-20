#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
  printf 'Usage: %s <fixture-id> <dest-dir>\n' "$0" >&2
  exit 1
fi

FIXTURE_ID="$1"
DEST_DIR="$2"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
FIXTURE_DIR="$SCRIPT_DIR/fixtures/$FIXTURE_ID"

if [ ! -d "$FIXTURE_DIR/commits" ]; then
  printf 'Fixture not found: %s\n' "$FIXTURE_DIR" >&2
  exit 1
fi

if [ -e "$DEST_DIR" ]; then
  if [ ! -d "$DEST_DIR" ]; then
    printf 'Destination exists and is not a directory: %s\n' "$DEST_DIR" >&2
    exit 1
  fi
  if [ -n "$(ls -A "$DEST_DIR")" ]; then
    printf 'Destination directory is not empty: %s\n' "$DEST_DIR" >&2
    exit 1
  fi
else
  mkdir -p "$DEST_DIR"
fi

git -C "$DEST_DIR" init -q

export GIT_AUTHOR_NAME="Eval Fixture"
export GIT_AUTHOR_EMAIL="eval@example.com"
export GIT_AUTHOR_DATE="2026-01-01T00:00:00Z"
export GIT_COMMITTER_NAME="Eval Fixture"
export GIT_COMMITTER_EMAIL="eval@example.com"
export GIT_COMMITTER_DATE="2026-01-01T00:00:00Z"

copy_overlay() {
  local src="$1"
  local dst="$2"
  shopt -s dotglob nullglob
  for item in "$src"/*; do
    local base
    base="$(basename "$item")"
    if [ "$base" = "MESSAGE" ] || [ "$base" = "DELETE" ]; then
      continue
    fi
    cp -R "$item" "$dst/"
  done
  shopt -u dotglob nullglob
}

for commit_dir in "$FIXTURE_DIR"/commits/[0-9][0-9]-*; do
  [ -d "$commit_dir" ] || continue
  if [ ! -f "$commit_dir/MESSAGE" ]; then
    printf 'Missing MESSAGE in %s\n' "$commit_dir" >&2
    exit 1
  fi

  copy_overlay "$commit_dir" "$DEST_DIR"

  if [ -f "$commit_dir/DELETE" ]; then
    while IFS= read -r relpath || [ -n "$relpath" ]; do
      [ -n "$relpath" ] || continue
      rm -f -- "$DEST_DIR/$relpath"
    done < "$commit_dir/DELETE"
  fi

  git -C "$DEST_DIR" add -A
  git -C "$DEST_DIR" -c commit.gpgsign=false commit -q -m "$(cat "$commit_dir/MESSAGE")"
done

git -C "$DEST_DIR" tag -f eval-base >/dev/null

if [ -d "$FIXTURE_DIR/worktree" ]; then
  copy_overlay "$FIXTURE_DIR/worktree" "$DEST_DIR"
fi

printf '%s\n' "$DEST_DIR"
