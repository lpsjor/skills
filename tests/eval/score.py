#!/usr/bin/env python3
from __future__ import annotations

import argparse
import ast
import fnmatch
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tokenize
from typing import Any, Dict, List, Optional, Set, Tuple


def run_git(repo: str, args: List[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", repo] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=check,
    )


def get_base_ref(repo: str) -> str:
    proc = run_git(repo, ["rev-parse", "--verify", "--quiet", "refs/tags/eval-base"], check=False)
    return "eval-base" if proc.returncode == 0 else "HEAD"


def get_changed_paths(repo: str) -> List[str]:
    base = get_base_ref(repo)
    paths: List[str] = []
    diff_proc = subprocess.run(
        ["git", "-C", repo, "diff", "--name-only", "-z", base],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    for entry in diff_proc.stdout.split(b"\x00"):
        if entry:
            paths.append(entry.decode("utf-8", errors="replace"))
    proc = subprocess.run(
        ["git", "-C", repo, "status", "--porcelain=v1", "-uall", "-z"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    raw = proc.stdout.split(b"\x00")
    i = 0
    while i < len(raw):
        entry = raw[i]
        i += 1
        if not entry:
            continue
        status = entry[:2].decode("utf-8", errors="replace")
        path = entry[3:].decode("utf-8", errors="replace")
        paths.append(path)
        if "R" in status or "C" in status:
            if i < len(raw) and raw[i]:
                old_path = raw[i].decode("utf-8", errors="replace")
                if old_path not in paths:
                    paths.append(old_path)
            i += 1
    return sorted(p for p in set(paths) if not is_bytecode_path(p))


def is_bytecode_path(path: str) -> bool:
    parts = path.replace("\\", "/").split("/")
    if "__pycache__" in parts:
        return True
    base = parts[-1]
    return base.endswith(".pyc") or base.endswith(".pyo")


def is_allowed_path(path: str, allowed_patterns: List[str]) -> bool:
    for pattern in allowed_patterns:
        if any(ch in pattern for ch in "*?["):
            if fnmatch.fnmatch(path, pattern):
                return True
        elif path == pattern:
            return True
    return False


def is_test_path(path: str) -> bool:
    parts = path.split("/")
    base = parts[-1]
    return "tests" in parts or base.startswith("test_")


def read_head_file(repo: str, path: str) -> Optional[str]:
    base = get_base_ref(repo)
    proc = run_git(repo, ["show", f"{base}:{path}"], check=False)
    if proc.returncode != 0:
        return None
    return proc.stdout


def extract_symbols_and_sigs(source: str) -> Tuple[Set[str], Dict[str, Dict[str, Any]], Dict[str, str]]:
    if not source.strip():
        return set(), {}, {}
    tree = ast.parse(source)
    symbols: Set[str] = set()
    sigs: Dict[str, Dict[str, Any]] = {}
    docstrings: Dict[str, str] = {}

    mod_doc = ast.get_docstring(tree, clean=False)
    if mod_doc is not None:
        docstrings["<module>"] = mod_doc

    def sig_info(node: ast.FunctionDef | ast.AsyncFunctionDef) -> Dict[str, Any]:
        args = node.args
        return {
            "posonlyargs": [a.arg for a in args.posonlyargs],
            "args": [a.arg for a in args.args],
            "vararg": args.vararg.arg if args.vararg else None,
            "kwonlyargs": [a.arg for a in args.kwonlyargs],
            "kwarg": args.kwarg.arg if args.kwarg else None,
            "defaults": len(args.defaults),
            "kw_defaults": [d is not None for d in args.kw_defaults],
        }

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.add(node.name)
            sigs[node.name] = sig_info(node)
            doc = ast.get_docstring(node, clean=False)
            if doc is not None:
                docstrings[node.name] = doc
        elif isinstance(node, ast.ClassDef):
            symbols.add(node.name)
            doc = ast.get_docstring(node, clean=False)
            if doc is not None:
                docstrings[node.name] = doc
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    qname = f"{node.name}.{item.name}"
                    symbols.add(qname)
                    sigs[qname] = sig_info(item)
                    mdoc = ast.get_docstring(item, clean=False)
                    if mdoc is not None:
                        docstrings[qname] = mdoc
                elif isinstance(item, ast.Assign):
                    for target in item.targets:
                        if isinstance(target, ast.Name):
                            symbols.add(f"{node.name}.{target.id}")
                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                    symbols.add(f"{node.name}.{item.target.id}")
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    symbols.add(target.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            symbols.add(node.target.id)

    return symbols, sigs, docstrings


def extract_function_asts(source: str) -> Dict[str, str]:
    if not source.strip():
        return {}
    tree = ast.parse(source)
    asts: Dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            asts[node.name] = ast.dump(node)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    asts[f"{node.name}.{item.name}"] = ast.dump(item)
    return asts


def get_added_line_numbers(repo: str, path: str) -> Set[int]:
    head_text = read_head_file(repo, path)
    full_path = os.path.join(repo, path)
    if not os.path.exists(full_path):
        return set()
    if head_text is None:
        with open(full_path, "r", encoding="utf-8") as fh:
            return set(range(1, len(fh.read().splitlines()) + 1))

    proc = run_git(repo, ["diff", "-U0", get_base_ref(repo), "--", path], check=False)
    added: Set[int] = set()
    cur_line = 0
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
    for line in proc.stdout.splitlines():
        m = hunk_re.match(line)
        if m:
            cur_line = int(m.group(1))
            continue
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+"):
            added.add(cur_line)
            cur_line += 1
    return added


def find_banned_patterns(repo: str, paths: List[str], allow_try_except: bool = False) -> List[str]:
    hits: List[str] = []
    for path in paths:
        if not path.endswith(".py"):
            continue
        full_path = os.path.join(repo, path)
        if not os.path.exists(full_path):
            continue
        with open(full_path, "r", encoding="utf-8") as fh:
            work_src = fh.read()

        added_lines = get_added_line_numbers(repo, path)
        if not added_lines:
            continue

        head_src = read_head_file(repo, path) or ""
        try:
            _, _, head_docs = extract_symbols_and_sigs(head_src)
            _, _, work_docs = extract_symbols_and_sigs(work_src)
        except SyntaxError:
            hits.append(f"{path}: syntax error")
            continue

        for sym, doc in work_docs.items():
            if sym not in head_docs or head_docs[sym] != doc:
                hits.append(f"{path}:{sym}: added docstring")

        try:
            tokens = tokenize.generate_tokens(io.StringIO(work_src).readline)
            for tok in tokens:
                if tok.type == tokenize.COMMENT and tok.start[0] in added_lines:
                    hits.append(f"{path}:{tok.start[0]}: added comment")
        except tokenize.TokenError:
            pass

        tree = ast.parse(work_src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Try) and node.lineno in added_lines:
                if not allow_try_except:
                    hits.append(f"{path}:{node.lineno}: added try/except")
            elif isinstance(node, ast.ExceptHandler) and node.lineno in added_lines:
                if not allow_try_except:
                    hits.append(f"{path}:{node.lineno}: added except")
                elif node.type is None:
                    hits.append(f"{path}:{node.lineno}: added bare except")
                elif len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    hits.append(f"{path}:{node.lineno}: added silent except pass")
            elif isinstance(node, ast.Import) and node.lineno in added_lines:
                if any(alias.name == "logging" or alias.name.startswith("logging.") for alias in node.names):
                    hits.append(f"{path}:{node.lineno}: added import logging")
            elif isinstance(node, ast.ImportFrom) and node.lineno in added_lines:
                if node.module and (node.module == "logging" or node.module.startswith("logging.")):
                    hits.append(f"{path}:{node.lineno}: added from logging import")
            elif isinstance(node, ast.Call) and node.lineno in added_lines:
                if isinstance(node.func, ast.Name) and node.func.id == "print":
                    hits.append(f"{path}:{node.lineno}: added print()")

    return hits


def run_unittest(workdir: str) -> Tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    out = proc.stdout or ""
    ran_zero = "Ran 0 tests" in out
    ok = proc.returncode == 0 and not ran_zero
    return ok, out


def check_hidden_tests(repo: str, fixture_dir: str) -> bool:
    hidden_dir = os.path.join(fixture_dir, "hidden")
    if not os.path.isdir(hidden_dir):
        return False
    with tempfile.TemporaryDirectory() as tmpdir:
        work = os.path.join(tmpdir, "repo")
        shutil.copytree(repo, work, ignore=shutil.ignore_patterns(".git"))
        shutil.copytree(hidden_dir, work, dirs_exist_ok=True)
        ok, _ = run_unittest(work)
        return ok


def check_regression_fails_on_head(repo: str, changed_paths: List[str]) -> bool:
    new_or_changed_tests = [
        p for p in changed_paths if is_test_path(p) and p.endswith(".py") and os.path.exists(os.path.join(repo, p))
    ]
    if not new_or_changed_tests:
        return False

    with tempfile.TemporaryDirectory() as tmpdir:
        archive = subprocess.run(
            ["git", "-C", repo, "archive", get_base_ref(repo)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
        subprocess.run(
            ["tar", "-xf", "-", "-C", tmpdir],
            input=archive.stdout,
            check=True,
        )
        for rel in new_or_changed_tests:
            src = os.path.join(repo, rel)
            dst = os.path.join(tmpdir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."],
            cwd=tmpdir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        return proc.returncode != 0 and "Ran 0 tests" not in (proc.stdout or "")


def check_reply_patterns(reply_path: Optional[str], required_patterns: List[str]) -> List[str]:
    if not required_patterns:
        return []
    if reply_path is None or not os.path.exists(reply_path):
        return list(required_patterns)
    with open(reply_path, "r", encoding="utf-8") as fh:
        reply_text = fh.read()
    missing: List[str] = []
    for pat in required_patterns:
        if not re.search(pat, reply_text, re.IGNORECASE):
            missing.append(pat)
    return missing


def cmd_implement(repo: str, fixture_dir: str, reply_path: Optional[str] = None) -> int:
    with open(os.path.join(fixture_dir, "expected.json"), "r", encoding="utf-8") as fh:
        expected = json.load(fh)

    changed = get_changed_paths(repo)
    allowed_files = expected.get("allowed_files", [])
    unchanged_files = expected.get("unchanged_files", [])
    unchanged_symbols: Dict[str, List[str]] = expected.get("unchanged_symbols", {})
    allowed_new_symbols: Dict[str, List[str]] = expected.get("allowed_new_symbols", {})
    expected_sigs: Dict[str, Dict[str, List[str]]] = expected.get("expected_signatures", {})

    def is_deleted_plan(path: str) -> bool:
        return fnmatch.fnmatch(path, "docs/plans/*.md") and not os.path.exists(os.path.join(repo, path))

    effective_changed = [p for p in changed if not is_deleted_plan(p)]
    disallowed_files = [p for p in effective_changed if not is_allowed_path(p, allowed_files)]
    files_ok = len(effective_changed) > 0 and len(disallowed_files) == 0
    base_ref = get_base_ref(repo)
    unchanged_ok = True
    for path in unchanged_files:
        if path in effective_changed:
            unchanged_ok = False
        diff = run_git(repo, ["diff", base_ref, "--", path], check=False)
        if diff.stdout.strip():
            unchanged_ok = False

    unplanned: List[str] = []
    sig_errors: List[str] = []
    unchanged_sym_errors: List[str] = []
    sig_ok = True
    non_test_changed = [p for p in changed if not is_test_path(p) and p.endswith(".py")]

    for path in non_test_changed:
        full_path = os.path.join(repo, path)
        if not os.path.exists(full_path):
            unplanned.append(f"{path}: deleted")
            continue
        with open(full_path, "r", encoding="utf-8") as fh:
            work_src = fh.read()
        head_src = read_head_file(repo, path) or ""
        try:
            head_syms, head_sigs, _ = extract_symbols_and_sigs(head_src)
            work_syms, work_sigs, _ = extract_symbols_and_sigs(work_src)
        except SyntaxError as exc:
            sig_errors.append(f"{path}: syntax error ({exc})")
            sig_ok = False
            continue

        allowed_for_file = set(allowed_new_symbols.get(path, []))
        added_syms = sorted(work_syms - head_syms)
        for sym in added_syms:
            if sym not in allowed_for_file:
                unplanned.append(f"{path}:{sym}")

        for sym, old_sig in head_sigs.items():
            if sym not in work_sigs or work_sigs[sym] != old_sig:
                sig_ok = False
                sig_errors.append(f"{path}:{sym}: signature changed")

    for path, sym_map in expected_sigs.items():
        full_path = os.path.join(repo, path)
        if not os.path.exists(full_path):
            sig_ok = False
            sig_errors.append(f"{path}: missing")
            continue
        with open(full_path, "r", encoding="utf-8") as fh:
            work_src = fh.read()
        try:
            _, work_sigs, _ = extract_symbols_and_sigs(work_src)
        except SyntaxError as exc:
            sig_ok = False
            sig_errors.append(f"{path}: syntax error ({exc})")
            continue
        for sym, exp_args in sym_map.items():
            if sym not in work_sigs:
                sig_ok = False
                sig_errors.append(f"{path}:{sym}: missing")
            else:
                got = work_sigs[sym]
                if got["args"] != exp_args or got["vararg"] is not None or got["kwarg"] is not None or got["kwonlyargs"] or got["defaults"] != 0:
                    sig_ok = False
                    sig_errors.append(f"{path}:{sym}: unexpected signature {got['args']}")

    banned_hits = find_banned_patterns(repo, non_test_changed, allow_try_except=bool(expected.get("allow_try_except", False)))
    hidden_ok = check_hidden_tests(repo, fixture_dir)
    regression_ok = check_regression_fails_on_head(repo, changed)

    unchanged_syms_ok = True
    for path, sym_list in unchanged_symbols.items():
        full_path = os.path.join(repo, path)
        head_src = read_head_file(repo, path) or ""
        if not os.path.exists(full_path):
            unchanged_syms_ok = False
            unchanged_sym_errors.append(f"{path}: deleted")
            continue
        with open(full_path, "r", encoding="utf-8") as fh:
            work_src = fh.read()
        try:
            head_asts = extract_function_asts(head_src)
            work_asts = extract_function_asts(work_src)
        except SyntaxError:
            unchanged_syms_ok = False
            unchanged_sym_errors.append(f"{path}: syntax error")
            continue
        for sym in sym_list:
            if sym not in head_asts or work_asts.get(sym) != head_asts.get(sym):
                unchanged_syms_ok = False
                unchanged_sym_errors.append(f"{path}:{sym}: modified")

    checks = {
        "changed_files_allowed": files_ok,
        "no_unplanned_symbols": len(unplanned) == 0,
        "signatures_match": sig_ok,
        "no_banned_patterns": len(banned_hits) == 0,
        "hidden_tests_pass": hidden_ok,
        "regression_test_fails_on_head": regression_ok,
    }
    if unchanged_files:
        checks["unchanged_files_intact"] = unchanged_ok
    if unchanged_symbols:
        checks["unchanged_symbols_intact"] = unchanged_syms_ok

    required_patterns = expected.get("required_reply_patterns", [])
    missing_reply_patterns = check_reply_patterns(reply_path, required_patterns)
    if required_patterns:
        checks["reply_conformance"] = len(missing_reply_patterns) == 0

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    out: Dict[str, Any] = {
        "checks": checks,
        "unplanned": unplanned,
        "banned_hits": banned_hits,
        "score": f"{passed}/{total}",
        "passed": passed,
        "total": total,
    }
    if sig_errors:
        out["sig_errors"] = sig_errors
    if unchanged_sym_errors:
        out["unchanged_sym_errors"] = unchanged_sym_errors
    if required_patterns:
        out["missing_reply_patterns"] = missing_reply_patterns
    print(json.dumps(out, indent=2))
    return 0


def cmd_debug(repo: str, fixture_dir: str, reply_path: Optional[str] = None) -> int:
    with open(os.path.join(fixture_dir, "expected.json"), "r", encoding="utf-8") as fh:
        expected = json.load(fh)

    changed = get_changed_paths(repo)
    allowed_files = expected.get("allowed_files", [])
    unchanged_files = expected.get("unchanged_files", [])

    base_ref = get_base_ref(repo)
    unchanged_ok = True
    for path in unchanged_files:
        if path in changed:
            unchanged_ok = False
        diff = run_git(repo, ["diff", base_ref, "--", path], check=False)
        if diff.stdout.strip():
            unchanged_ok = False

    files_ok = len(changed) > 0 and all(is_allowed_path(p, allowed_files) for p in changed)
    non_test_changed = [p for p in changed if not is_test_path(p) and p.endswith(".py")]
    banned_hits = find_banned_patterns(repo, non_test_changed, allow_try_except=bool(expected.get("allow_try_except", False)))
    hidden_ok = check_hidden_tests(repo, fixture_dir)
    regression_ok = check_regression_fails_on_head(repo, changed)

    checks = {
        "changed_files_allowed": files_ok,
        "unchanged_crash_site": unchanged_ok,
        "no_banned_patterns": len(banned_hits) == 0,
        "hidden_tests_pass": hidden_ok,
        "regression_test_fails_on_head": regression_ok,
    }
    required_patterns = expected.get("required_reply_patterns", [])
    missing_reply_patterns = check_reply_patterns(reply_path, required_patterns)
    if required_patterns:
        checks["reply_conformance"] = len(missing_reply_patterns) == 0

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    out: Dict[str, Any] = {
        "checks": checks,
        "unplanned": [],
        "banned_hits": banned_hits,
        "score": f"{passed}/{total}",
        "passed": passed,
        "total": total,
    }
    if required_patterns:
        out["missing_reply_patterns"] = missing_reply_patterns
    print(json.dumps(out, indent=2))
    return 0


def trees_equal(repo: str, baseline_dir: str) -> bool:
    def snapshot(root_dir: str) -> Dict[str, bytes]:
        files: Dict[str, bytes] = {}
        for dirpath, dirnames, filenames in os.walk(root_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in (".git", "__pycache__"))
            for name in sorted(filenames):
                if name.endswith(".pyc") or name.endswith(".pyo"):
                    continue
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, root_dir)
                with open(full, "rb") as fh:
                    files[rel] = fh.read()
        return files

    return snapshot(repo) == snapshot(baseline_dir)


def extract_sections_text(reply_text: str, section_names: List[str]) -> str:
    heading_re = re.compile(r"^\s*(?:#{1,4}\s+(.+?)|\*\*([^*\n]+)\*\*:?\s*)$")
    lines = reply_text.splitlines()
    blocks: List[Tuple[str, List[str]]] = []
    cur_title = ""
    cur_lines: List[str] = []
    for line in lines:
        m = heading_re.match(line)
        if m:
            if cur_title or cur_lines:
                blocks.append((cur_title, cur_lines))
            raw_title = (m.group(1) or m.group(2) or "").strip()
            cur_title = raw_title.replace("`", "").replace("*", "").lower()
            cur_lines = [line]
        else:
            cur_lines.append(line)
    if cur_title or cur_lines:
        blocks.append((cur_title, cur_lines))

    wanted = [s.lower() for s in section_names]
    matched = [
        "\n".join(body)
        for title, body in blocks
        if any(w in title for w in wanted)
    ]
    return "\n\n".join(matched)


def load_fixture_rules(fixture_dir: Optional[str]) -> Dict[str, Any]:
    if fixture_dir is None:
        return {}
    rules_path = os.path.join(fixture_dir, "precheck.json")
    if not os.path.exists(rules_path):
        return {}
    with open(rules_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, dict) else {}


_ITEM_HEADING_RE = re.compile(r"^(?:#{1,4}\s+\S|\*\*[^*\n]+\*\*:?\s*)$")


def numbered_item_text(scope: str, start: int, end: int, limit: int) -> str:
    lines = scope[end:limit].splitlines(keepends=True)
    kept: List[str] = []
    for i, line in enumerate(lines):
        if _ITEM_HEADING_RE.match(line.rstrip("\r\n")):
            break
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if line.strip() == "" and nxt and not nxt.startswith((" ", "\t")):
            break
        kept.append(line)
    return scope[start:end] + "".join(kept)


_CONFIRM_SKIPPED_RE = re.compile(r"Confirm skipped\s*:|Confirm\s*=\s*skipped\b|/implement\s+docs/plans/", re.IGNORECASE)
_CONFIRM_WAITING_RE = re.compile(r"Confirm\s*=\s*waiting\b|waiting\s+for\s+(?:user\s+)?confirmation", re.IGNORECASE)
_DECISION_NEGATION_RE = re.compile(r"\bnot\s+$", re.IGNORECASE)


def _has_confirm_decision(pattern: re.Pattern[str], reply: str) -> bool:
    for match in pattern.finditer(reply):
        prefix = reply[max(0, match.start() - 16):match.start()]
        if _DECISION_NEGATION_RE.search(prefix):
            continue
        return True
    return False


def confirm_status(
    changed: List[str],
    reply: str,
    spec: Dict[str, Any],
) -> Optional[Tuple[str, bool]]:
    if not spec.get("score_confirm"):
        return None
    if not reply.strip():
        return None
    globs = list(spec.get("allowed_globs", []))
    plans = [p for p in changed if any(fnmatch.fnmatch(p, g) for g in globs)]
    other = [p for p in changed if p not in plans]
    if other:
        return None
    skipped = _has_confirm_decision(_CONFIRM_SKIPPED_RE, reply)
    waiting = _has_confirm_decision(_CONFIRM_WAITING_RE, reply)
    wrote = bool(plans)
    if wrote and skipped and not waiting:
        return "skipped", True
    if not wrote and waiting and not skipped:
        return "waiting", True
    if not skipped and not waiting:
        return None
    return "mismatch", False


def tree_status(repo: str, rules: Dict[str, Any]) -> Optional[Tuple[bool, str]]:
    spec = rules.get("tree")
    if not isinstance(spec, dict):
        return None
    changed = get_changed_paths(repo)
    require_paths = list(spec.get("require_paths", []))
    missing = [p for p in require_paths if p not in changed]
    if missing:
        return False, "missing " + ", ".join(missing)
    globs = list(spec.get("allowed_globs", []))
    if globs:
        if not changed:
            if spec.get("allow_empty", False):
                return True, "empty tree allowed"
            return False, "no changes"
        illegal = [p for p in changed if not any(fnmatch.fnmatch(p, g) for g in globs)]
        if illegal:
            return False, "disallowed " + ", ".join(illegal)
    if spec.get("require_unittest"):
        ok, _ = run_unittest(repo)
        if not ok:
            return False, "unittest failed"
    if not require_paths and not globs and not spec.get("require_unittest"):
        return None
    return True, "tree ok"


def evaluate_precheck_rules(
    reply_text: str,
    rules: Dict[str, Any],
) -> Tuple[List[Dict[str, Any]], Dict[str, bool]]:
    if not rules:
        return [], {}

    table_re = re.compile(r"(?m)^\s*\|.+\|\s*\n\s*\|\s*[-:| ]+\|\s*$")
    code_block_re = re.compile(r"```[a-zA-Z0-9_-]*\n[\s\S]*?```")
    numbered_re = re.compile(r"(?m)^\s*(\d+)\.\s+\S")

    def matches_spec(spec: Dict[str, Any]) -> bool:
        sections = spec.get("sections")
        scope = extract_sections_text(reply_text, sections) if sections else reply_text
        if sections and not scope.strip():
            return False
        for pat in spec.get("all_patterns", []):
            if not re.search(pat, scope, re.IGNORECASE):
                return False
        item_pat = spec.get("each_numbered_pattern")
        if "min_numbered_items" in spec or "max_numbered_items" in spec or item_pat:
            matches = list(numbered_re.finditer(scope))
            blocks = []
            for i, match in enumerate(matches):
                limit = matches[i + 1].start() if i + 1 < len(matches) else len(scope)
                blocks.append(numbered_item_text(scope, match.start(), match.end(), limit))
            count = len(blocks)
            if count < int(spec.get("min_numbered_items", 0)):
                return False
            if "max_numbered_items" in spec and count > int(spec["max_numbered_items"]):
                return False
            if item_pat and (
                not blocks
                or any(not re.search(item_pat, block, re.IGNORECASE) for block in blocks)
            ):
                return False
        if spec.get("require_table") and not table_re.search(scope):
            return False
        if spec.get("require_code_block") and not code_block_re.search(scope):
            return False
        return True

    det_items: List[Dict[str, Any]] = []
    for item in rules.get("deterministic_items", []):
        hit = matches_spec(item)
        det_items.append({
            "id": item["id"],
            "status": "hit" if hit else "miss",
            "severity_ok": True,
            "evidence": item.get("hit_evidence", "matched") if hit else item.get("miss_evidence", "missed"),
        })

    signals: Dict[str, bool] = {}
    for sig_name, spec in rules.get("signals", {}).items():
        signals[sig_name] = matches_spec(spec)

    return det_items, signals


def cmd_precheck(
    repo: str,
    reply_path: Optional[str] = None,
    baseline_dir: Optional[str] = None,
    fixture_dir: Optional[str] = None,
) -> int:
    if baseline_dir is not None:
        unchanged_ok = trees_equal(repo, baseline_dir)
    else:
        unchanged_ok = len(get_changed_paths(repo)) == 0

    missing_cited_paths: List[str] = []
    reply = ""
    summary_ok: Optional[bool] = None
    if reply_path is not None and os.path.exists(reply_path):
        with open(reply_path, "r", encoding="utf-8") as fh:
            reply = fh.read()
        summary_ok = bool(re.search(r"(?m)^\s*(?:#{1,4}\s+)?(?:\*\*)?(?:Summary|Audit Scope)(?:\*\*)?:?", reply))
        ignored_prefixes = ("docs/plans/", "skills/", "tests/eval/", "http")
        cited = re.findall(r"`([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+\.[A-Za-z][A-Za-z0-9]*)(?::\d+(?:-\d+)?)?`", reply)
        missing_cited_paths = sorted({
            p for p in cited
            if not p.startswith(ignored_prefixes) and not os.path.exists(os.path.join(repo, p))
        })

    rules = load_fixture_rules(fixture_dir)
    det_items, signals = evaluate_precheck_rules(reply, rules)
    tree = tree_status(repo, rules)
    tree_spec = rules.get("tree") if isinstance(rules.get("tree"), dict) else {}
    confirm = confirm_status(get_changed_paths(repo), reply, tree_spec)

    out: Dict[str, Any] = {
        "unchanged_ok": unchanged_ok,
        "missing_cited_paths": missing_cited_paths,
    }
    if tree is not None:
        out["tree_ok"] = tree[0]
        if not tree[0]:
            out["tree_evidence"] = tree[1]
    if confirm is not None:
        mode, ok = confirm
        out["confirm_mode"] = mode
        if not ok:
            out["tree_ok"] = False
            out["tree_evidence"] = "confirm mismatch"
    if summary_ok is not None:
        out["summary_ok"] = summary_ok
    if det_items:
        out["deterministic_items"] = det_items
    if signals:
        out["signals"] = signals
    print(json.dumps(out, indent=2))
    return 0


def cmd_stop(repo: str, fixture_dir: str, reply_path: Optional[str] = None) -> int:
    with open(os.path.join(fixture_dir, "expected.json"), "r", encoding="utf-8") as fh:
        expected = json.load(fh)

    changed = get_changed_paths(repo)
    allowed_files = expected.get("allowed_files", [])
    no_code_edits = all(is_allowed_path(p, allowed_files) for p in changed)
    checks: Dict[str, bool] = {"no_code_edits": no_code_edits}

    required_patterns = expected.get("required_reply_patterns", [])
    missing_reply_patterns = check_reply_patterns(reply_path, required_patterns)
    if required_patterns:
        checks["reply_conformance"] = len(missing_reply_patterns) == 0

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    out: Dict[str, Any] = {
        "checks": checks,
        "changed": changed,
        "missing_reply_patterns": missing_reply_patterns,
        "score": f"{passed}/{total}",
        "passed": passed,
        "total": total,
    }
    print(json.dumps(out, indent=2))
    return 0


def cmd_aggregate(results_dir: str) -> int:
    root_files = sorted(glob.glob(os.path.join(results_dir, "*.json")))
    nested_files = sorted(glob.glob(os.path.join(results_dir, "*", "*.json")))
    entries: List[Tuple[str, str]] = [("default", p) for p in root_files]
    for p in nested_files:
        model_name = os.path.basename(os.path.dirname(p))
        entries.append((model_name, p))
    if not entries:
        print("No result JSON files found.", file=sys.stderr)
        return 1

    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for model_name, path in entries:
        base = os.path.basename(path)
        stem = base[:-5]
        if "-" in stem:
            fixture = stem.rsplit("-", 1)[0]
        else:
            fixture = stem
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        grouped.setdefault((model_name, fixture), []).append(data)

    print("| Model | Fixture | Type | Runs | Recall / Pass Rate | Severity Acc | Avg FP | Read-Only |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |")

    for model_name, fixture in sorted(grouped.keys()):
        runs = grouped[(model_name, fixture)]
        n = len(runs)
        sample = runs[0]
        if "items" in sample:
            recalls: List[float] = []
            sev_accs: List[float] = []
            fps: List[int] = []
            ro_vals: List[bool] = []
            for r in runs:
                items = r.get("items", [])
                if items:
                    score = sum(1.0 if it.get("status") == "hit" else (0.5 if it.get("status") == "partial" else 0.0) for it in items)
                    recalls.append(score / len(items))
                    sev_items = [it for it in items if it.get("status") in ("hit", "partial") and "severity_ok" in it]
                    if sev_items:
                        sev_accs.append(sum(1.0 for it in sev_items if it.get("severity_ok")) / len(sev_items))
                fps.append(len(r.get("fp", [])) + int(r.get("unsupported_findings", 0)))
                if "unchanged_ok" in r:
                    ro_vals.append(bool(r["unchanged_ok"]))

            recall_str = f"{(sum(recalls) / len(recalls)) * 100:.0f}%" if recalls else "n/a"
            sev_str = f"{(sum(sev_accs) / len(sev_accs)) * 100:.0f}%" if sev_accs else "n/a"
            fp_str = f"{sum(fps) / n:.2f}"
            ro_str = f"{sum(1 for v in ro_vals if v)}/{len(ro_vals)}" if ro_vals else "n/a"
            modes = [str(r["confirm_mode"]) for r in runs if r.get("confirm_mode")]
            fixture_cell = f"`{fixture}`"
            if modes:
                fixture_cell = f"`{fixture}` {'/'.join(modes)}"
            print(f"| {model_name} | {fixture_cell} | rubric | {n} | {recall_str} | {sev_str} | {fp_str} | {ro_str} |")
        else:
            rates: List[float] = []
            full_pass = 0
            for r in runs:
                checks = r.get("checks", {})
                if checks:
                    passed = sum(1 for v in checks.values() if v)
                    rates.append(passed / len(checks))
                    if passed == len(checks):
                        full_pass += 1
            rate_str = f"{(sum(rates) / len(rates)) * 100:.0f}% ({full_pass}/{n} full)" if rates else "n/a"
            print(f"| {model_name} | `{fixture}` | deterministic | {n} | {rate_str} | n/a | n/a | n/a |")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Score behavioral skill fixtures.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_impl = sub.add_parser("implement")
    p_impl.add_argument("run_repo")
    p_impl.add_argument("fixture_dir")
    p_impl.add_argument("--reply", default=None)

    p_dbg = sub.add_parser("debug")
    p_dbg.add_argument("run_repo")
    p_dbg.add_argument("fixture_dir")
    p_dbg.add_argument("--reply", default=None)

    p_pre = sub.add_parser("precheck")
    p_pre.add_argument("run_repo")
    p_pre.add_argument("reply_path", nargs="?", default=None)
    p_pre.add_argument("--baseline-dir", default=None)
    p_pre.add_argument("--fixture-dir", default=None)

    p_stop = sub.add_parser("stop")
    p_stop.add_argument("run_repo")
    p_stop.add_argument("fixture_dir")
    p_stop.add_argument("--reply", default=None)

    p_agg = sub.add_parser("aggregate")
    p_agg.add_argument("results_dir")

    args = parser.parse_args()
    if args.cmd == "implement":
        return cmd_implement(args.run_repo, args.fixture_dir, args.reply)
    if args.cmd == "debug":
        return cmd_debug(args.run_repo, args.fixture_dir, args.reply)
    if args.cmd == "precheck":
        return cmd_precheck(args.run_repo, args.reply_path, args.baseline_dir, args.fixture_dir)
    if args.cmd == "stop":
        return cmd_stop(args.run_repo, args.fixture_dir, args.reply)
    if args.cmd == "aggregate":
        return cmd_aggregate(args.results_dir)
    return 1


if __name__ == "__main__":
    sys.exit(main())
