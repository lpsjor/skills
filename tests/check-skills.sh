#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
MAX_SKILL_WORDS=800
MAX_REF_WORDS=800
MAX_REFS_PER_SKILL=3
MAX_LINE_WORDS=35
MAX_CELL_WORDS=25
MAX_PARENS_PER_LINE=1
MAX_MUST_PER_SKILL=6
FAILURES=0

fail() {
  printf 'FAIL: %s\n' "$1" >&2
  FAILURES=$((FAILURES + 1))
}

for skill_file in "$ROOT_DIR"/skills/*/SKILL.md; do
  skill_dir="$(dirname "$skill_file")"
  skill_name="$(basename "$skill_dir")"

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

  if grep -qE 'HANDOFF-|/handoff' "$skill_file"; then
    fail "$skill_name: forbidden reference to HANDOFF- or /handoff"
  fi

  if [ "$skill_name" != "review" ]; then
    bad_review_subagent="$(grep -n 'fresh subagent' "$skill_file" | grep -E '`/?review`' | grep -v 'review/SKILL.md' || true)"
    if [ -n "$bad_review_subagent" ]; then
      fail "$skill_name: fresh subagent review call missing review/SKILL.md"
    fi
    bad_insession="$(grep -n 'in-session' "$skill_file" | grep 'review' | grep -v 'unavailable' || true)"
    if [ -n "$bad_insession" ]; then
      fail "$skill_name: in-session review allowed without unavailable guard"
    fi
  fi

  if ! grep -qE '\*\*(Summary|Audit Scope):?\*\*' "$skill_file"; then
    fail "$skill_name: missing human-readable Summary or Audit Scope closing section"
  fi

  ref_count=0
  if [ -d "$skill_dir/references" ]; then
    for ref_file in "$skill_dir"/references/*.md; do
      [ -f "$ref_file" ] || continue
      ref_count=$((ref_count + 1))
      ref_words="$(wc -w < "$ref_file" | tr -d ' ')"
      if [ "$ref_words" -gt "$MAX_REF_WORDS" ]; then
        fail "$skill_name/$(basename "$ref_file"): $ref_words words exceeds limit ($MAX_REF_WORDS)"
      fi
    done
    if [ "$ref_count" -gt "$MAX_REFS_PER_SKILL" ]; then
      fail "$skill_name: $ref_count reference files exceeds limit ($MAX_REFS_PER_SKILL)"
    fi
  fi
done

if ! grep -Eq "${MAX_SKILL_WORDS}\`?[[:space:]]+words" "$ROOT_DIR/README.md"; then
  fail "README.md: missing MAX_SKILL_WORDS ($MAX_SKILL_WORDS) budget"
fi
if ! grep -Eq "${MAX_LINE_WORDS}\`?[[:space:]]+words/line" "$ROOT_DIR/README.md"; then
  fail "README.md: missing MAX_LINE_WORDS ($MAX_LINE_WORDS) budget"
fi

py_rc=0
python3 - "$ROOT_DIR" "$MAX_LINE_WORDS" "$MAX_CELL_WORDS" "$MAX_PARENS_PER_LINE" "$MAX_MUST_PER_SKILL" <<'PY' || py_rc=$?
import glob
import os
import re
import sys

root = sys.argv[1]
max_line_words = int(sys.argv[2])
max_cell_words = int(sys.argv[3])
max_parens = int(sys.argv[4])
max_must = int(sys.argv[5])

failures = 0

def fail(msg: str) -> None:
    global failures
    print(f"FAIL: {msg}", file=sys.stderr)
    failures += 1

sep_re = re.compile(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$")
ref_re = re.compile(r"(?:(?:\.\./)?[a-z0-9_-]+/)?references/[a-zA-Z0-9._-]+\.md")

def check_markdown_budgets(path: str, label: str, is_skill: bool) -> None:
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    in_fm = False
    in_code = False
    must_count = 0
    over_lines = []
    over_cells = []
    over_parens = []

    for idx, line in enumerate(lines, 1):
        if idx == 1 and line == "---":
            in_fm = True
            continue
        if in_fm:
            if line == "---":
                in_fm = False
            continue
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if is_skill:
            must_count += len(re.findall(r"\bMUST\b", line))

        skill_dir = os.path.dirname(path) if is_skill else os.path.dirname(os.path.dirname(path))
        for m in ref_re.finditer(line):
            rel = m.group(0)
            if rel.startswith("references/") or rel.startswith("../"):
                target = os.path.normpath(os.path.join(skill_dir, rel))
            else:
                target = os.path.join(root, "skills", rel)
            if not os.path.isfile(target):
                fail(f"{label}: L{idx} broken reference link '{rel}'")

        stripped = line.strip()
        if stripped.startswith("|"):
            if sep_re.match(stripped):
                continue
            inner = stripped.strip("|")
            cells = [c.strip() for c in inner.split("|")]
            for c_idx, cell in enumerate(cells, 1):
                cw = len(cell.split())
                if cw > max_cell_words:
                    over_cells.append(f"L{idx}C{c_idx}({cw}w)")
        else:
            words = len(line.split())
            if words > max_line_words:
                over_lines.append(f"L{idx}({words}w)")
            cleaned = re.sub(r"`[^`]*`", "", line)
            cleaned = re.sub(r"\]\([^)]*\)", "]", cleaned)
            parens = cleaned.count("(")
            if parens > max_parens:
                over_parens.append(f"L{idx}({parens})")

    if is_skill and must_count > max_must:
        fail(f"{label}: {must_count} MUST keywords exceeds limit ({max_must})")
    if over_lines:
        fail(f"{label}: prose lines exceed {max_line_words} words: {' '.join(over_lines)}")
    if over_cells:
        fail(f"{label}: table cells exceed {max_cell_words} words: {' '.join(over_cells)}")
    if over_parens:
        fail(f"{label}: prose lines exceed {max_parens} parenthetical: {' '.join(over_parens)}")

required_terms = {
    "brainstorm": ["Delete-First"],
    "debug": ["Symptom at", "Origin at", "unreproduced", "max 2 fix rounds"],
    "implement": ["git stash", "Prerequisite", "Do not transplant", "tickets", "Unplanned additions", "max 2 fix rounds"],
    "retro": ["No lesson", "commit", "/tmp", "fail-then-pass"],
    "review": ["Defects", "Advisory", "Challenges", "LGTM", "[vs. plan]", "lockfiles", "Empty input", "Sketch:"],
    "simplify": ["breaking-external", "breaking-internal", "Pain diagnosis", "git blame", "Phase 1", "--numstat", "max 2 fix rounds"],
    "spec": ["secrets", "PII", "Surface Budget", "Non-Goals"],
}

for skill_file in sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md"))):
    skill_name = os.path.basename(os.path.dirname(skill_file))
    check_markdown_budgets(skill_file, skill_name, is_skill=True)
    if skill_name in required_terms:
        with open(skill_file, "r", encoding="utf-8") as fh:
            skill_text = fh.read()
        for term in required_terms[skill_name]:
            if term not in skill_text:
                fail(f"{skill_name}: missing required contract term '{term}'")
    ref_terms = {
        "implement": {"multi-slice.md": ["done-when", "obsolete", "impl/"]},
        "simplify": {"modes.md": ["inconclusive", "limiter"]},
    }
    wanted_refs = ref_terms.get(skill_name, {})
    for ref_name, terms in wanted_refs.items():
        ref_path = os.path.join(os.path.dirname(skill_file), "references", ref_name)
        with open(ref_path, "r", encoding="utf-8") as fh:
            ref_text = fh.read()
        for term in terms:
            if term not in ref_text:
                fail(f"{skill_name}/{ref_name}: missing required contract term '{term}'")
    for ref_file in sorted(glob.glob(os.path.join(os.path.dirname(skill_file), "references", "*.md"))):
        check_markdown_budgets(ref_file, f"{skill_name}/{os.path.basename(ref_file)}", is_skill=False)

sys.exit(min(failures, 255))
PY
if [ "$py_rc" -gt 0 ]; then
  FAILURES=$((FAILURES + py_rc))
fi

if [ "$FAILURES" -gt 0 ]; then
  printf 'Checked skills with %d failure(s).\n' "$FAILURES" >&2
  exit 1
fi

printf 'All skill checks passed.\n'
