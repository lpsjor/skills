#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
MAX_SKILL_WORDS=1000
MAX_LINE_WORDS=55
FAILURES=0

fail() {
  printf 'FAIL: %s\n' "$1" >&2
  FAILURES=$((FAILURES + 1))
}

for skill_file in "$ROOT_DIR"/skills/*/SKILL.md; do
  skill_name="$(basename "$(dirname "$skill_file")")"

  bare_diff_lines="$(awk '
    {
      rest = $0
      while (match(rest, /git diff([^[:alnum:]_-]|$)/)) {
        after = substr(rest, RSTART + 8)
        if (after !~ /^ (HEAD|[^[:space:]`]+[.][.][^[:space:]`]+|--cached|--staged)([[:space:]`.,;:)]|$)/) {
          printf "L%d ", NR
          break
        }
        rest = after
      }
    }
  ' "$skill_file")"
  if [ -n "$bare_diff_lines" ]; then
    fail "$skill_name: bare 'git diff' without HEAD or explicit range: $bare_diff_lines"
  fi

  if grep -n 'git status --short' "$skill_file" | grep -qv -- '-uall'; then
    fail "$skill_name: 'git status --short' missing -uall"
  fi

  if grep -n 'git log' "$skill_file" | grep -qv -- '--no-merges'; then
    fail "$skill_name: 'git log' missing --no-merges"
  fi

  total_words="$(wc -w < "$skill_file" | tr -d ' ')"
  if [ "$total_words" -gt "$MAX_SKILL_WORDS" ]; then
    fail "$skill_name: $total_words words exceeds limit ($MAX_SKILL_WORDS)"
  fi

  over_lines="$(awk -v max="$MAX_LINE_WORDS" '
    NR == 1 && /^---$/ { in_fm = 1; next }
    in_fm && /^---$/ { in_fm = 0; next }
    in_fm { next }
    /^```/ { in_code = !in_code; next }
    in_code { next }
    NF > max { printf "L%d(%dw) ", NR, NF }
  ' "$skill_file")"
  if [ -n "$over_lines" ]; then
    fail "$skill_name: lines exceed $MAX_LINE_WORDS words: $over_lines"
  fi

  if [ "$skill_name" = "review" ]; then
    if grep -q '^disable-model-invocation: true$' "$skill_file"; then
      fail "review: must not set disable-model-invocation: true"
    fi
  else
    if ! grep -q '^disable-model-invocation: true$' "$skill_file"; then
      fail "$skill_name: missing disable-model-invocation: true"
    fi
  fi

  if ! grep -q "skills/$skill_name/SKILL.md" "$ROOT_DIR/README.md"; then
    fail "$skill_name: missing link in README.md"
  fi

  if ! awk 'NR == 1 && /^---$/ { ok = 1; next } ok && /^---$/ { closed = 1; exit } END { exit !(ok && closed) }' "$skill_file"; then
    fail "$skill_name: missing or unclosed YAML frontmatter"
  fi

  if ! grep -q "^name: $skill_name$" "$skill_file"; then
    fail "$skill_name: frontmatter name does not match directory"
  fi

  if ! grep -qE '^description: .+' "$skill_file"; then
    fail "$skill_name: missing non-empty frontmatter description"
  fi

  if [ "$skill_name" != "handoff" ] && grep -q 'HANDOFF-' "$skill_file"; then
    next_line="$(grep '^[[:space:]]*6\. \*\*Next:\*\*' "$ROOT_DIR/skills/handoff/SKILL.md" || true)"
    if ! printf '%s' "$next_line" | grep -q "\`$skill_name\`"; then
      fail "handoff: Next line missing '$skill_name' (references HANDOFF-)"
    fi
    if ! grep -q 'recorded branch against `HEAD`' "$skill_file"; then
      fail "$skill_name: references HANDOFF- without recorded branch against HEAD check"
    fi
  fi

  if [ "$skill_name" != "review" ]; then
    bad_review_subagent="$(grep -n 'fresh subagent' "$skill_file" | grep '`review`' | grep -v 'review/SKILL.md' || true)"
    if [ -n "$bad_review_subagent" ]; then
      fail "$skill_name: fresh subagent review call missing review/SKILL.md"
    fi
  fi
done

handoff_file="$ROOT_DIR/skills/handoff/SKILL.md"
handoff_targets="$(awk '
  /^[[:space:]]*6\. \*\*Next:\*\*/ { print; next }
  /^## Exit/ { in_exit = 1; next }
  in_exit && /^## / { in_exit = 0; next }
  in_exit { print }
' "$handoff_file" | grep -oE '`/?[a-z]+([[:space:]]|`)' | tr -d '`/ ' | sort -u || true)"
if [ -z "$handoff_targets" ]; then
  fail "handoff: no target skills found in Next/Exit"
fi
for target in $handoff_targets; do
  target_file="$ROOT_DIR/skills/$target/SKILL.md"
  if [ ! -f "$target_file" ]; then
    fail "handoff: Next/Exit references unknown skill '$target'"
  elif ! grep -q 'HANDOFF-' "$target_file"; then
    fail "handoff: Next/Exit references '$target' which does not handle HANDOFF-"
  fi
done

if [ "$FAILURES" -gt 0 ]; then
  printf 'Checked skills with %d failure(s).\n' "$FAILURES" >&2
  exit 1
fi

printf 'All skill checks passed.\n'
