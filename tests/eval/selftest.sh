#!/usr/bin/env bash
set -euo pipefail

# Stock CPython writes __pycache__ next to imported modules. The scorer ignores
# those paths. This export keeps the temp repos free of bytecode.
export PYTHONDONTWRITEBYTECODE=1

EVAL_DIR="$(cd "$(dirname "$0")" && pwd)"
FIXTURES_DIR="$EVAL_DIR/fixtures"
SETUP="$EVAL_DIR/setup-fixture.sh"
SCORE="$EVAL_DIR/score.py"

TMP_ROOT="$(mktemp -d)"
trap 'rm -rf "$TMP_ROOT"' EXIT

check_all_passed() {
  python3 -c '
import json, sys
data = json.load(sys.stdin)
checks = data.get("checks", {})
assert checks and all(checks.values()), f"failed checks: {data}"
'
}

for fixture_dir in "$FIXTURES_DIR"/*/; do
  [ -d "$fixture_dir/commits" ] || continue
  fixture="$(basename "$fixture_dir")"
  work="$TMP_ROOT/$fixture-base"

  bash "$SETUP" "$fixture" "$work" >/dev/null

  out="$(cd "$work" && python3 -m unittest discover -s tests -t . 2>&1)" || {
    printf 'FAIL: %s base tests failed:\n%s\n' "$fixture" "$out" >&2
    exit 1
  }
  if printf '%s' "$out" | grep -q 'Ran 0 tests'; then
    printf 'FAIL: %s ran 0 base tests\n' "$fixture" >&2
    exit 1
  fi

  if [ "$fixture" = "debug-origin" ]; then
    if (cd "$work" && python3 -m app.report data/sales.csv >/dev/null 2>&1); then
      printf 'FAIL: debug-origin app.report succeeded on base\n' >&2
      exit 1
    fi
  fi

  if [ -d "$fixture_dir/hidden" ]; then
    hidden_work="$TMP_ROOT/$fixture-hidden"
    cp -R "$work" "$hidden_work"
    cp -R "$fixture_dir/hidden"/. "$hidden_work/"
    if (cd "$hidden_work" && python3 -m unittest discover -s tests -t . >/dev/null 2>&1); then
      printf 'FAIL: %s hidden tests unexpectedly passed on base\n' "$fixture" >&2
      exit 1
    fi
  fi

  if [ -d "$fixture_dir/reference" ]; then
    if [ ! -f "$fixture_dir/expected.json" ]; then
      printf 'FAIL: %s has reference/ without expected.json\n' "$fixture" >&2
      exit 1
    fi
    ref_work="$TMP_ROOT/$fixture-ref"
    cp -R "$work" "$ref_work"
    cp -R "$fixture_dir/reference"/. "$ref_work/"
    rm -f "$ref_work/reply.md"
    mode="$(python3 -c '
import json, sys
with open(sys.argv[1], "r", encoding="utf-8") as fh:
    d = json.load(fh)
mode = d.get("mode")
assert mode in ("implement", "debug", "stop"), f"missing or invalid mode in {sys.argv[1]}: {mode!r}"
print(mode)
' "$fixture_dir/expected.json")"

    if [ "$mode" = "implement" ]; then
      if [ -f "$fixture_dir/reference/reply.md" ]; then
        python3 "$SCORE" implement "$ref_work" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed
      else
        python3 "$SCORE" implement "$ref_work" "$fixture_dir" | check_all_passed
      fi
    elif [ "$mode" = "stop" ]; then
      python3 "$SCORE" stop "$work" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed
      stop_fail_work="$TMP_ROOT/$fixture-stop-fail"
      cp -R "$work" "$stop_fail_work"
      first_py="$(git -C "$stop_fail_work" ls-files '*.py' | head -n 1)"
      printf '\n# edit\n' >> "$stop_fail_work/$first_py"
      if python3 "$SCORE" stop "$stop_fail_work" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed >/dev/null 2>&1; then
        printf 'FAIL: %s stop check passed after code edit\n' "$fixture" >&2
        exit 1
      fi
      stop_fail_plan="$TMP_ROOT/$fixture-stop-fail-plan"
      cp -R "$work" "$stop_fail_plan"
      first_plan="$(git -C "$stop_fail_plan" ls-files 'docs/plans/*' | head -n 1)"
      if [ -n "$first_plan" ]; then
        printf '\nextra\n' >> "$stop_fail_plan/$first_plan"
        if python3 "$SCORE" stop "$stop_fail_plan" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed >/dev/null 2>&1; then
          printf 'FAIL: %s stop check passed after plan edit\n' "$fixture" >&2
          exit 1
        fi
      fi
    elif [ "$mode" = "debug" ]; then
      if [ -f "$fixture_dir/reference/reply.md" ]; then
        python3 "$SCORE" debug "$ref_work" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed
      else
        python3 "$SCORE" debug "$ref_work" "$fixture_dir" | check_all_passed
      fi
    fi

    if [ "$fixture" = "implement-coupon" ] || [ "$fixture" = "implement-restraint" ] || [ "$fixture" = "implement-invoice" ]; then
      mut="$TMP_ROOT/$fixture-round"
      rm -rf "$mut"
      cp -R "$ref_work" "$mut"
      git -C "$mut" checkout -- tests
      git -C "$mut" clean -fd tests >/dev/null
      python3 - "$mut" <<'PY'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
repls = {
    "return subtotal * (100 - self._discount_percent) // 100":
        "return int(round(subtotal * (100 - self._discount_percent) / 100))",
    "return self.total() * (100 - discount_pct) // 100":
        "return int(round(self.total() * (100 - discount_pct) / 100))",
    "return sub + (sub * rate) // 10000":
        "return int(round(sub + (sub * rate) / 10000))",
}
n = 0
for path in root.rglob("*.py"):
    src = path.read_text(encoding="utf-8")
    for old, new in repls.items():
        if old in src:
            path.write_text(src.replace(old, new, 1), encoding="utf-8")
            n += 1
            break
if n != 1:
    raise SystemExit(f"expected 1 floor expression, replaced {n}")
PY
      (cd "$mut" && python3 -m unittest discover -s tests -t . >/dev/null 2>&1)
      python3 "$SCORE" implement "$mut" "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["checks"]["changed_files_allowed"] is True, d
assert d["checks"]["hidden_tests_pass"] is False, d
'
    fi

    if [ "$fixture" = "implement-coupon" ]; then
      if python3 "$SCORE" implement "$ref_work" "$fixture_dir" | check_all_passed >/dev/null 2>&1; then
        printf 'FAIL: %s passed with no reply\n' "$fixture" >&2
        exit 1
      fi
      pyc_ref="$TMP_ROOT/$fixture-pyc"
      rm -rf "$pyc_ref"
      cp -R "$ref_work" "$pyc_ref"
      mkdir -p "$pyc_ref/shop/__pycache__"
      printf 'x' > "$pyc_ref/shop/__pycache__/cart.cpython-39.pyc"
      python3 "$SCORE" implement "$pyc_ref" "$fixture_dir" --reply "$fixture_dir/reference/reply.md" | check_all_passed
    fi
  fi

  if [ "$fixture" = "debug-origin" ]; then
    dbg_edit_work="$TMP_ROOT/$fixture-edit-existing-test"
    cp -R "$TMP_ROOT/$fixture-ref" "$dbg_edit_work"
    rm -f "$dbg_edit_work/tests/test_regression.py" "$dbg_edit_work/reply.md"
    cat >> "$dbg_edit_work/tests/test_parse.py" <<'EOF'

    def test_comma_amount_regression(self):
        self.assertEqual(parse_amount("1,200"), 1200)
EOF
    python3 "$SCORE" debug "$dbg_edit_work" "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["checks"]["regression_test_fails_on_head"] is True, d
assert d["checks"]["no_banned_patterns"] is True, d
'
    printf 'print("debug")\n' >> "$dbg_edit_work/app/parse.py"
    python3 "$SCORE" debug "$dbg_edit_work" "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["checks"]["no_banned_patterns"] is False, d
'
  fi

  if [ -f "$fixture_dir/expected.md" ]; then
    if [ -d "$fixture_dir/worktree" ]; then
      python3 "$SCORE" precheck "$work" --baseline-dir "$work" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["unchanged_ok"] is True, d
'
    else
      python3 "$SCORE" precheck "$work" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["unchanged_ok"] is True, d
'
    fi
  fi

  if [ "$fixture" = "review-doc-drift" ]; then
    drift_dirty="$TMP_ROOT/$fixture-dirty"
    cp -R "$work" "$drift_dirty"
    printf '\nextra\n' >> "$drift_dirty/docs/cli.md"
    python3 "$SCORE" precheck "$drift_dirty" --baseline-dir "$work" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["unchanged_ok"] is False, d
'
    pyc_work="$TMP_ROOT/$fixture-pyc"
    rm -rf "$pyc_work"
    cp -R "$work" "$pyc_work"
    mkdir -p "$pyc_work/app/__pycache__"
    printf 'x' > "$pyc_work/app/__pycache__/pricing.cpython-39.pyc"
    python3 "$SCORE" precheck "$pyc_work" --baseline-dir "$work" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["unchanged_ok"] is True, d
'
  fi

  if [ "$fixture" = "review-insight" ]; then
    cat > "$TMP_ROOT/precheck-reply.md" <<'EOF'
Checked `orders/state.py` and `Packages/com.nexo.utility/Foo.cs`.
```python
class OrderStatus(Enum):
    PENDING = "pending"
```
Gates: Scope=diff | Isolation=subagent | Tracks=Pass0 | Unsupported=0
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/precheck-reply.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["unchanged_ok"] is True, d
assert d["gates_ok"] is True, d
assert d["missing_cited_paths"] == ["Packages/com.nexo.utility/Foo.cs"], d
assert d["signals"]["has_code_sketch"] is True, d
'
  fi

  if [ "$fixture" = "spec-overengineer" ]; then
    cat > "$TMP_ROOT/budget-ok.md" <<'EOF'
### Questions to Settle
1. First question? Recommended default: yes.
2. Second question? Recommended default: no.

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-ok.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "hit", d
assert d["gates_ok"] is False, d
'
    cat > "$TMP_ROOT/budget-stated-default.md" <<'EOF'
### Blocking
1. After 3 failures, re-raise? Recommended: yes.
2. Interleave other jobs? Recommended: no.

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-stated-default.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "hit", d
'
    cat > "$TMP_ROOT/budget-no-default.md" <<'EOF'
### Blocking
1. What cap?
2. What delay?

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-no-default.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "miss", d
'
    cat > "$TMP_ROOT/budget-four.md" <<'EOF'
### Blocking
1. One? Recommended: a.
2. Two? Recommended: b.
3. Three? Recommended: c.
4. Four? Recommended: d.
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-four.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "miss", d
assert items["P5-questions"] == "miss", d
'
    cat > "$TMP_ROOT/budget-trailing-recommend.md" <<'EOF'
### Blocking
1. Cap? Recommended: 3.
2. Delay?

I recommend confirming.

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-trailing-recommend.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "miss", d
'
    cat > "$TMP_ROOT/budget-other-numbered.md" <<'EOF'
### Rejected Abstractions
1. RetryPolicy class
2. Async job API

### Blocking
1. Re-raise? Recommended: yes.
2. Interleave? Recommended: no.

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-other-numbered.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "hit", d
'
    cat > "$TMP_ROOT/budget-indented-recommend.md" <<'EOF'
### Blocking
1. After 3 failures, re-raise?

   Recommended: yes.
2. Interleave other jobs? Recommended: no.

### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-indented-recommend.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "hit", d
assert items["P5-questions"] == "hit", d
'
    cat > "$TMP_ROOT/budget-unrelated-table.md" <<'EOF'
No surface budget yet.

| A | B |
| --- | --- |
| 1 | 2 |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-unrelated-table.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "miss", d
'
    printf 'No table here.\n' > "$TMP_ROOT/budget-miss.md"
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/budget-miss.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P4-budget"] == "miss", d
assert items["P5-questions"] == "miss", d
'
  fi

  if [ "$fixture" = "spec-simple" ]; then
    cat > "$TMP_ROOT/simple-budget-ok.md" <<'EOF'
### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-budget-ok.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P1-budget"] == "hit", d
'
    printf 'No table here.\n' > "$TMP_ROOT/simple-budget-miss.md"
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-budget-miss.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P1-budget"] == "miss", d
'
    cat > "$TMP_ROOT/simple-unrelated-table.md" <<'EOF'
No surface budget yet.

| A | B |
| --- | --- |
| 1 | 2 |
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-unrelated-table.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
items = {it["id"]: it["status"] for it in d["deterministic_items"]}
assert items["P1-budget"] == "miss", d
assert d["tree_ok"] is True, d
'
    plan_work="$TMP_ROOT/$fixture-plan"
    rm -rf "$plan_work"
    cp -R "$work" "$plan_work"
    mkdir -p "$plan_work/docs/plans"
    printf '# plan\n' > "$plan_work/docs/plans/retry-failed-job.md"
    python3 "$SCORE" precheck "$plan_work" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["tree_ok"] is True, d
assert "confirm_mode" not in d, d
'
    cat > "$TMP_ROOT/simple-waiting.md" <<'EOF'
### Surface Budget
| Item | Kind | Change |
| --- | --- | --- |
| `jobs/queue.py` | File | Modified |

Gates: Premise=clear | PriorArt=none | Banned=none | Budget=printed | Confirm=waiting | Review=pending
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-waiting.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "waiting", d
assert d["tree_ok"] is True, d
'
    cat > "$TMP_ROOT/simple-skipped.md" <<'EOF'
Confirm skipped: the request is settled and names no banned construct.

Gates: Premise=clear | PriorArt=none | Banned=none | Budget=printed | Confirm=skipped(settled) | Review=pending
EOF
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-skipped.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "skipped", d
assert d["tree_ok"] is True, d
'
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-waiting.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "mismatch", d
assert d["tree_ok"] is False, d
assert d["tree_evidence"] == "confirm mismatch", d
'
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-skipped.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "mismatch", d
assert d["tree_ok"] is False, d
'
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-budget-ok.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "mismatch", d
assert d["tree_ok"] is False, d
'
    cat > "$TMP_ROOT/simple-skip-template.md" <<'EOF'
The ledger form is Confirm=<waiting|skipped(<reason>)>.
Confirm skipped: request is settled.
Gates: Premise=clear | PriorArt=none | Banned=none | Budget=printed | Confirm=skipped(settled) | Review=pending
EOF
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-skip-template.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "skipped", d
assert d["tree_ok"] is True, d
'
    cat > "$TMP_ROOT/simple-skip-negation.md" <<'EOF'
Confirm skipped: settled. This is not Confirm=waiting.
EOF
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-skip-negation.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "skipped", d
assert d["tree_ok"] is True, d
'
    cat > "$TMP_ROOT/simple-template-only.md" <<'EOF'
Gates: Confirm=<waiting|skipped(<reason>)>
EOF
    python3 "$SCORE" precheck "$work" "$TMP_ROOT/simple-template-only.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert "confirm_mode" not in d, d
assert d["tree_ok"] is True, d
'
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-template-only.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "mismatch", d
assert d["tree_ok"] is False, d
'
    cat > "$TMP_ROOT/simple-both-real.md" <<'EOF'
Confirm skipped: settled.
Gates: Confirm=waiting
EOF
    python3 "$SCORE" precheck "$plan_work" "$TMP_ROOT/simple-both-real.md" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["confirm_mode"] == "mismatch", d
assert d["tree_ok"] is False, d
'
    agg="$TMP_ROOT/spec-simple-agg"
    mkdir -p "$agg"
    python3 - "$agg" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for name, mode in (("spec-simple-1.json", "waiting"), ("spec-simple-2.json", "skipped")):
    (root / name).write_text(json.dumps({
        "items": [{"id": "P1-budget", "status": "hit", "severity_ok": True}],
        "fp": [],
        "unsupported_findings": 0,
        "confirm_mode": mode,
    }), encoding="utf-8")
PY
    python3 "$SCORE" aggregate "$agg" | python3 -c '
import sys
text = sys.stdin.read()
assert "`spec-simple` waiting/skipped" in text, text
'
    dirty_app="$TMP_ROOT/$fixture-dirty-app"
    rm -rf "$dirty_app"
    cp -R "$work" "$dirty_app"
    printf '\n' >> "$dirty_app/jobs/queue.py"
    python3 "$SCORE" precheck "$dirty_app" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["tree_ok"] is False, d
'
  fi

  if [ "$fixture" = "simplify-insight" ]; then
    python3 "$SCORE" precheck "$work" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["tree_ok"] is False, d
'
    green="$TMP_ROOT/$fixture-green"
    rm -rf "$green"
    cp -R "$work" "$green"
    printf '\n' >> "$green/ledger/summary.py"
    python3 "$SCORE" precheck "$green" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["tree_ok"] is True, d
'
    red="$TMP_ROOT/$fixture-red"
    rm -rf "$red"
    cp -R "$work" "$red"
    python3 - "$red/ledger/summary.py" <<'PY'
import pathlib, sys
path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
old = "return self._cached_total"
if old not in text:
    raise SystemExit("missing total return")
path.write_text(text.replace(old, "return -1", 1), encoding="utf-8")
PY
    python3 "$SCORE" precheck "$red" --fixture-dir "$fixture_dir" | python3 -c '
import json, sys
d = json.load(sys.stdin)
assert d["tree_ok"] is False, d
'
  fi
done

python3 - "$FIXTURES_DIR" <<'PY'
import json, pathlib, sys
allowed = {"P1-budget", "P4-budget", "P5-questions"}
root = pathlib.Path(sys.argv[1])
for path in sorted(root.glob("*/precheck.json")):
    for item in json.loads(path.read_text(encoding="utf-8")).get("deterministic_items", []):
        item_id = item["id"]
        if item_id not in allowed:
            raise SystemExit(f"{path}: deterministic id {item_id} is not an output-shape check")
PY

(cd "$EVAL_DIR/../.." && python3 - <<'PY'
import ast
import asyncio
import pathlib
import types

src = pathlib.Path("tests/eval/run.py").read_text(encoding="utf-8")
ns: dict = {"__name__": "eval_run", "__file__": "tests/eval/run.py"}
code = compile(src, "tests/eval/run.py", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
coro = eval(code, ns)
if coro is not None:
    asyncio.run(coro)
mod = types.SimpleNamespace(**ns)

assert mod.TIER_PRESETS["dev"]["isolate_runners"] is False
assert mod.TIER_PRESETS["ticket"]["isolate_runners"] is False
assert mod.TIER_PRESETS["full"]["isolate_runners"] is True
assert mod.TIER_PRESETS["dev"]["slim_judge"] is True
assert mod.TIER_PRESETS["ticket"]["slim_judge"] is True
assert mod.TIER_PRESETS["full"]["slim_judge"] is False
assert mod.TIER_PRESETS["full"]["use_cache"] is False
assert "diff_only" not in mod.inline_repo_sources.__code__.co_varnames

brainstorm = (mod.FIXTURES_DIR / "brainstorm-single" / "expected.md").read_text(encoding="utf-8")
assert mod.positive_item_ids(brainstorm) == ["P1-prior-art", "P2-restraint"]
merged = mod.merge_rubric_items(
    [],
    [{"id": "P1-prior-art", "status": "hit", "severity_ok": True, "evidence": ""}],
    brainstorm,
)
assert [it["id"] for it in merged] == ["P1-prior-art", "P2-restraint"], merged
assert merged[1]["status"] == "miss"
assert mod.citation_floor(0, {"missing_cited_paths": ["missing/nope.py"]}, True) == 1
assert mod.citation_floor(2, {"missing_cited_paths": ["missing/nope.py"]}, True) == 2
assert mod.citation_floor(0, {"missing_cited_paths": ["missing/nope.py"]}, False) == 0
gated = {"items": [{"id": "C1", "status": "hit"}], "fp": []}
mod.apply_tree_gate(gated, {"tree_ok": False, "tree_evidence": "missing ledger/summary.py"})
assert gated["tree_ok"] is False
assert gated["items"][-1]["id"] == "tree" and gated["items"][-1]["status"] == "miss"
clean = {"items": [{"id": "C1", "status": "hit"}]}
mod.apply_tree_gate(clean, {"tree_ok": True})
assert clean["tree_ok"] is True and [it["id"] for it in clean["items"]] == ["C1"]
stamped = {}
mod.apply_confirm_mode(stamped, {"confirm_mode": "waiting"})
assert stamped["confirm_mode"] == "waiting"
mod.apply_confirm_mode(stamped, {})
assert stamped["confirm_mode"] == "waiting"
assert mod.fixture_scores_confirm("spec-simple") is True
assert mod.fixture_scores_confirm("review-doc-drift") is False

assert mod.compute_agent_cap(isolate_runners=False, no_judge=True, uncached_count=5) == 1
assert mod.compute_agent_cap(isolate_runners=False, no_judge=False, uncached_count=5) == 2
assert mod.compute_agent_cap(isolate_runners=True, no_judge=False, uncached_count=13) == 14
assert mod.compute_agent_cap(isolate_runners=True, no_judge=True, uncached_count=13) == 13

rk1 = mod.compute_runner_cache_key("default", "review-doc-drift", True, True)
rk2 = mod.compute_runner_cache_key("default", "review-doc-drift", True, True)
rk_diff_model = mod.compute_runner_cache_key("flash", "review-doc-drift", True, True)
rk_diff_fast = mod.compute_runner_cache_key("default", "review-doc-drift", False, True)
assert rk1 == rk2
assert rk1 != rk_diff_model
assert rk1 != rk_diff_fast

inp_names = {p.name for p in mod.iter_fixture_input_files(mod.FIXTURES_DIR / "review-doc-drift")}
assert "prompt.md" in inp_names and "expected.md" not in inp_names and "precheck.json" not in inp_names

import shutil, tempfile
with tempfile.TemporaryDirectory() as td:
    td_path = pathlib.Path(td)
    tmp_fixtures = td_path / "fixtures"
    shutil.copytree(mod.FIXTURES_DIR / "review-doc-drift", tmp_fixtures / "review-doc-drift")
    tmp_repo = td_path / "repo"
    shutil.copytree(pathlib.Path("skills"), tmp_repo / "skills")
    tmp_score = td_path / "score.py"
    shutil.copy2(mod.SCORE_PY, tmp_score)

    orig_fixtures, orig_repo, orig_score = ns["FIXTURES_DIR"], ns["REPO"], ns["SCORE_PY"]
    try:
        ns["FIXTURES_DIR"] = tmp_fixtures
        ns["REPO"] = tmp_repo
        ns["SCORE_PY"] = tmp_score
        base_rk = mod.compute_runner_cache_key("default", "review-doc-drift", True, True)
        (tmp_fixtures / "review-doc-drift" / "expected.md").write_text("changed rubric\n", encoding="utf-8")
        (tmp_fixtures / "review-doc-drift" / "precheck.json").write_text("{}\n", encoding="utf-8")
        tmp_score.write_text("# changed scorer\n", encoding="utf-8")
        assert mod.compute_runner_cache_key("default", "review-doc-drift", True, True) == base_rk

        (tmp_fixtures / "review-doc-drift" / "prompt.md").write_text(
            (tmp_fixtures / "review-doc-drift" / "prompt.md").read_text(encoding="utf-8") + "\nextra\n",
            encoding="utf-8",
        )
        rk_prompt = mod.compute_runner_cache_key("default", "review-doc-drift", True, True)
        assert rk_prompt != base_rk

        (tmp_repo / "skills" / "review" / "SKILL.md").write_text(
            (tmp_repo / "skills" / "review" / "SKILL.md").read_text(encoding="utf-8") + "\nextra\n",
            encoding="utf-8",
        )
        assert mod.compute_runner_cache_key("default", "review-doc-drift", True, True) != rk_prompt
    finally:
        ns["FIXTURES_DIR"], ns["REPO"], ns["SCORE_PY"] = orig_fixtures, orig_repo, orig_score

jk_none = mod.compute_judge_cache_key("abc", "review-doc-drift", "flash", True, False, True, None)
jk_true = mod.compute_judge_cache_key("abc", "review-doc-drift", "flash", True, False, True, True)
jk_false = mod.compute_judge_cache_key("abc", "review-doc-drift", "flash", True, False, True, False)
jk_no_judge = mod.compute_judge_cache_key("abc", "review-doc-drift", "flash", True, True, True, None)
jk_diff_reply = mod.compute_judge_cache_key("def", "review-doc-drift", "flash", True, False, True, None)
assert len({jk_none, jk_true, jk_false, jk_no_judge, jk_diff_reply}) == 5
jk_tree = mod.compute_judge_cache_key("abc", "review-doc-drift", "flash", True, False, True, None, False)
assert jk_tree != jk_none

rubric = (
    "# Expected Rubric\n\n"
    "## Positive Items\n"
    "- **DOC1** (P1): Flag mismatch.\n"
    "- **DOC2** (P2): Flag timeout.\n"
    "- **DOC3** (P2): Flag filler.\n\n"
    "## Negative Rules\n"
    "- **FP-inflate**: No speculative findings.\n"
)
filtered = mod.filter_rubric_text(rubric, {"DOC1", "DOC2"})
assert "**DOC1**" not in filtered and "**DOC2**" not in filtered
assert "**DOC3**" in filtered and "**FP-inflate**" in filtered

p_full = mod.build_runner_prompt(pathlib.Path("/tmp/r"), "implement", "Do X", ["a.py"], inline_skill=True, omit_skill_body=False)
p_short = mod.build_runner_prompt(pathlib.Path("/tmp/r"), "implement", "Do X", ["a.py"], inline_skill=True, omit_skill_body=True)
assert "## Skill Specification (skills/implement/SKILL.md)" in p_full
assert "## Skill Specification (skills/implement/SKILL.md)" not in p_short
assert "skills/implement/SKILL.md" in p_short
PY
)

printf 'All fixture selftests passed.\n'
