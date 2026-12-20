from __future__ import annotations

import hashlib
import json
import os
import pathlib
import random
import re
import shutil
import subprocess

REPO = pathlib.Path(os.getcwd())
if not (REPO / "skills").is_dir():
    raise RuntimeError(f"Expected skills repo root as cwd, got {REPO}")
EVAL_DIR = REPO / "tests" / "eval"
FIXTURES_DIR = EVAL_DIR / "fixtures"
SCORE_PY = EVAL_DIR / "score.py"
SETUP_SH = EVAL_DIR / "setup-fixture.sh"
CACHE_DIR = EVAL_DIR / "results" / ".cache"

MODEL_MAP = {
    "default": "inherit",
    "flash_lite": "flash_lite",
    "flash": "flash",
    "pro": "pro",
}

TIER_PRESETS = {
    "dev": {
        "fast_readonly": True,
        "changed_only": True,
        "models": ["flash"],
        "runs": 1,
        "use_cache": True,
        "batch_readonly": True,
        "slim_judge": True,
        "short_circuit_precheck": True,
        "no_judge": True,
        "isolate_runners": False,
    },
    "ticket": {
        "fast_readonly": True,
        "changed_only": True,
        "models": ["default"],
        "runs": 1,
        "use_cache": True,
        "batch_readonly": True,
        "slim_judge": True,
        "short_circuit_precheck": True,
        "no_judge": False,
        "isolate_runners": False,
    },
    "full": {
        "fast_readonly": False,
        "changed_only": False,
        "models": ["default"],
        "runs": 1,
        "use_cache": False,
        "batch_readonly": False,
        "slim_judge": False,
        "short_circuit_precheck": False,
        "no_judge": False,
        "isolate_runners": True,
    },
}

BATCH_RUNNER_SCHEMA = {
    "type": "object",
    "properties": {
        "responses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "fixture": {"type": "string"},
                    "reply": {"type": "string"},
                },
                "required": ["fixture", "reply"],
            },
        }
    },
    "required": ["responses"],
}

RUN_ITEM_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "status": {"type": "string", "enum": ["hit", "partial", "miss"]},
                    "severity_ok": {"type": "boolean"},
                    "evidence": {"type": "string"},
                },
                "required": ["id", "status", "severity_ok", "evidence"],
            },
        },
        "fp": {"type": "array", "items": {"type": "string"}},
        "unsupported_findings": {"type": "integer"},
    },
    "required": ["id", "items", "fp", "unsupported_findings"],
}

BATCH_JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "fixtures": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "fixture": {"type": "string"},
                    "runs": {
                        "type": "array",
                        "items": RUN_ITEM_SCHEMA,
                    },
                },
                "required": ["fixture", "runs"],
            },
        }
    },
    "required": ["fixtures"],
}

REF_LINK_RE = re.compile(r"(?:[a-z0-9_-]+/)?references/[a-zA-Z0-9._-]+\.md")
RUBRIC_ITEM_RE = re.compile(r"^\s*-\s+\*\*([A-Za-z0-9_-]+)\*\*")


def compute_agent_cap(isolate_runners: bool, no_judge: bool, uncached_count: int) -> int:
    if isolate_runners:
        return uncached_count + (0 if no_judge else 1)
    return 1 if no_judge else 2


def parse_prompt(fixture_dir: pathlib.Path) -> tuple[dict, str]:
    lines = (fixture_dir / "prompt.md").read_text(encoding="utf-8").splitlines()
    meta: dict = {
        "skill": "none",
        "readonly": False,
        "check_citations": False,
    }
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            idx += 1
            break
        if ":" in line:
            key, val = line.split(":", 1)
            k = key.strip().lower()
            v = val.strip()
            if k == "skill":
                meta["skill"] = v
            elif k in ("readonly", "check_citations"):
                meta[k] = v.lower() == "true"
            idx += 1
        else:
            break
    return meta, "\n".join(lines[idx:]).strip()


def load_skill_inline(skill_name: str, include_refs: bool = False) -> str:
    skill_dir = REPO / "skills" / skill_name
    skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    blocks = [f"## Skill Specification (skills/{skill_name}/SKILL.md)\n{skill_text}"]
    if include_refs:
        seen: set[pathlib.Path] = set()
        for m in REF_LINK_RE.finditer(skill_text):
            rel = m.group(0)
            target = (skill_dir / rel) if rel.startswith("references/") else (REPO / "skills" / rel)
            if target.is_file() and target not in seen:
                seen.add(target)
                rel_from_repo = target.relative_to(REPO)
                blocks.append(f"## Referenced File ({rel_from_repo})\n{target.read_text(encoding='utf-8')}")
    return "\n\n".join(blocks)


def iter_fixture_input_files(fixture_dir: pathlib.Path) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    prompt_file = fixture_dir / "prompt.md"
    if prompt_file.is_file():
        files.append(prompt_file)
    for sub in ("commits", "worktree"):
        sub_dir = fixture_dir / sub
        if sub_dir.is_dir():
            for p in sorted(sub_dir.rglob("*")):
                if p.is_file():
                    files.append(p)
    return files


def compute_runner_cache_key(
    model_label: str,
    fixture: str,
    use_fast_inline: bool,
    inline_skill: bool,
) -> str:
    h = hashlib.sha256()
    fixture_dir = FIXTURES_DIR / fixture
    meta, _ = parse_prompt(fixture_dir)
    skill_name = meta["skill"]

    header = json.dumps(
        {
            "v": 6,
            "kind": "runner",
            "model": model_label,
            "fixture": fixture,
            "fast_inline": use_fast_inline,
            "inline_skill": inline_skill,
        },
        sort_keys=True,
    )
    h.update(header.encode("utf-8"))
    if skill_name != "none":
        h.update(load_skill_inline(skill_name, include_refs=True).encode("utf-8"))
    for p in iter_fixture_input_files(fixture_dir):
        rel = p.relative_to(fixture_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(p.read_bytes())
    return h.hexdigest()[:24]


def compute_judge_cache_key(
    reply_sha256: str,
    fixture: str,
    judge_model_name: str,
    slim_judge_flag: bool,
    no_judge_flag: bool,
    short_circuit_flag: bool,
    unchanged_ok: bool | None,
    tree_ok: bool | None = None,
) -> str:
    h = hashlib.sha256()
    fixture_dir = FIXTURES_DIR / fixture
    header = json.dumps(
        {
            "v": 6,
            "kind": "judge",
            "reply_sha256": reply_sha256,
            "fixture": fixture,
            "judge_model": "" if no_judge_flag else judge_model_name,
            "slim_judge": slim_judge_flag if not no_judge_flag else False,
            "no_judge": no_judge_flag,
            "short_circuit": short_circuit_flag,
            "unchanged_ok": unchanged_ok,
            "tree_ok": tree_ok,
        },
        sort_keys=True,
    )
    h.update(header.encode("utf-8"))
    h.update(SCORE_PY.read_bytes())
    for name in ("expected.md", "precheck.json"):
        p = fixture_dir / name
        if p.is_file():
            h.update(name.encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()[:24]


def compute_det_cache_key(
    model_label: str,
    fixture: str,
    use_fast_inline: bool,
    inline_skill: bool,
) -> str:
    h = hashlib.sha256()
    fixture_dir = FIXTURES_DIR / fixture
    runner_key = compute_runner_cache_key(model_label, fixture, use_fast_inline, inline_skill)
    header = json.dumps({"v": 6, "kind": "det", "runner_key": runner_key}, sort_keys=True)
    h.update(header.encode("utf-8"))
    h.update(SCORE_PY.read_bytes())
    exp_json = fixture_dir / "expected.json"
    if exp_json.is_file():
        h.update(exp_json.read_bytes())
    hidden_dir = fixture_dir / "hidden"
    if hidden_dir.is_dir():
        for p in sorted(hidden_dir.rglob("*")):
            if p.is_file():
                h.update(p.relative_to(fixture_dir).as_posix().encode("utf-8"))
                h.update(p.read_bytes())
    return h.hexdigest()[:24]


def runner_cache_paths(runner_key: str, n: int) -> tuple[pathlib.Path, pathlib.Path]:
    slot_dir = CACHE_DIR / "runner" / runner_key
    return slot_dir / f"reply-{n}.md", slot_dir / f"meta-{n}.json"


def judge_cache_path(judge_key: str, n: int) -> pathlib.Path:
    return CACHE_DIR / "judge" / judge_key / f"score-{n}.json"


def det_cache_paths(det_key: str, n: int) -> tuple[pathlib.Path, pathlib.Path]:
    slot_dir = CACHE_DIR / "det" / det_key
    return slot_dir / f"run-{n}.md", slot_dir / f"run-{n}.json"


def load_runner_cache(runner_key: str, n: int) -> tuple[pathlib.Path, dict] | None:
    c_md, c_meta = runner_cache_paths(runner_key, n)
    if not (c_md.is_file() and c_meta.is_file()):
        return None
    try:
        meta = json.loads(c_meta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(meta, dict) or "unchanged_ok" not in meta:
        return None
    return c_md, meta


def save_runner_cache(
    runner_key: str,
    n: int,
    reply_path: pathlib.Path,
    meta: dict,
) -> None:
    if not reply_path.is_file():
        return
    c_md, c_meta = runner_cache_paths(runner_key, n)
    c_md.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(reply_path, c_md)
    payload = {
        "unchanged_ok": meta.get("unchanged_ok"),
        "tree_ok": meta.get("tree_ok"),
    }
    if meta.get("tree_evidence"):
        payload["tree_evidence"] = meta["tree_evidence"]
    if meta.get("confirm_mode"):
        payload["confirm_mode"] = meta["confirm_mode"]
    c_meta.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def save_judge_cache(judge_key: str, n: int, json_path: pathlib.Path) -> None:
    if not json_path.is_file():
        return
    c_json = judge_cache_path(judge_key, n)
    c_json.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(json_path, c_json)


def save_det_cache(det_key: str, n: int, reply_path: pathlib.Path, json_path: pathlib.Path) -> None:
    if not (reply_path.is_file() and json_path.is_file()):
        return
    c_md, c_json = det_cache_paths(det_key, n)
    c_md.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(reply_path, c_md)
    shutil.copy2(json_path, c_json)


def fixture_has_tree(fixture: str) -> bool:
    path = FIXTURES_DIR / fixture / "precheck.json"
    if not path.is_file():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and isinstance(data.get("tree"), dict)


def positive_item_ids(expected_text: str) -> list[str]:
    ids: list[str] = []
    in_positive = False
    for line in expected_text.splitlines():
        if line.startswith("## "):
            in_positive = line.strip() == "## Positive Items"
            continue
        if not in_positive:
            continue
        match = RUBRIC_ITEM_RE.match(line)
        if match:
            ids.append(match.group(1))
    return ids


def merge_rubric_items(det_items: list, judge_items: list, expected_text: str) -> list:
    det_ids = {it.get("id") for it in det_items}
    merged = list(det_items) + [it for it in judge_items if it.get("id") not in det_ids]
    present = {it.get("id") for it in merged}
    for item_id in positive_item_ids(expected_text):
        if item_id not in present:
            merged.append({
                "id": item_id,
                "status": "miss",
                "severity_ok": False,
                "evidence": "omitted",
            })
    return merged


def citation_floor(judge_count: int, pre: dict, check_citations: bool) -> int:
    cited = len(pre.get("missing_cited_paths", [])) if check_citations else 0
    return max(int(judge_count), cited)


def fixture_scores_confirm(fixture: str) -> bool:
    path = FIXTURES_DIR / fixture / "precheck.json"
    if not path.is_file():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    tree = data.get("tree") if isinstance(data, dict) else None
    return isinstance(tree, dict) and bool(tree.get("score_confirm"))


def apply_confirm_mode(out_obj: dict, pre: dict) -> None:
    mode = pre.get("confirm_mode")
    if mode:
        out_obj["confirm_mode"] = mode


def apply_tree_gate(out_obj: dict, pre: dict) -> None:
    if "tree_ok" not in pre:
        return
    out_obj["tree_ok"] = bool(pre["tree_ok"])
    if pre["tree_ok"]:
        return
    items = out_obj["items"]
    if any(it.get("id") == "tree" for it in items):
        return
    items.append({
        "id": "tree",
        "status": "miss",
        "severity_ok": True,
        "evidence": pre.get("tree_evidence", "tree check failed"),
    })


def filter_rubric_text(expected_text: str, det_ids: set[str]) -> str:
    if not det_ids:
        return expected_text
    kept: list[str] = []
    for line in expected_text.splitlines():
        m = RUBRIC_ITEM_RE.match(line)
        if m and m.group(1) in det_ids:
            continue
        kept.append(line)
    return "\n".join(kept)


def discover_changed_targets() -> tuple[set[str], set[str]]:
    changed_paths: set[str] = set()
    diff_proc = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--name-only", "master..HEAD"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if diff_proc.returncode == 0:
        changed_paths.update(p for p in diff_proc.stdout.splitlines() if p)
    status_proc = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain=v1", "-uall"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    for line in status_proc.stdout.splitlines():
        if len(line) > 3:
            path = line[3:].strip()
            if " -> " in path:
                path = path.split(" -> ", 1)[1]
            changed_paths.add(path)

    changed_skills: set[str] = set()
    changed_refs: set[str] = set()
    changed_fixtures: set[str] = set()
    for p in changed_paths:
        parts = pathlib.PurePosixPath(p).parts
        if len(parts) >= 2 and parts[0] == "skills":
            changed_skills.add(parts[1])
            if len(parts) >= 4 and parts[2] == "references":
                changed_refs.add(f"{parts[1]}/references/{parts[3]}")
        elif len(parts) >= 4 and parts[:3] == ("tests", "eval", "fixtures"):
            changed_fixtures.add(parts[3])

    if changed_refs:
        for skill_md in (REPO / "skills").glob("*/SKILL.md"):
            text = skill_md.read_text(encoding="utf-8")
            for ref in changed_refs:
                if ref in text:
                    changed_skills.add(skill_md.parent.name)

    return changed_skills, changed_fixtures


def discover_fixtures(
    requested: list[str] | None,
    skills: list[str] | None,
    changed_only: bool = False,
) -> list[str]:
    all_names = sorted(
        p.name
        for p in FIXTURES_DIR.iterdir()
        if p.is_dir() and (p / "commits").is_dir()
    )
    if requested:
        names = list(requested)
    elif skills:
        skill_set = set(skills)
        names = [f for f in all_names if parse_prompt(FIXTURES_DIR / f)[0]["skill"] in skill_set]
    elif changed_only:
        changed_skills, changed_fixtures = discover_changed_targets()
        names = [
            f for f in all_names
            if f in changed_fixtures or parse_prompt(FIXTURES_DIR / f)[0]["skill"] in changed_skills
        ]
    else:
        names = all_names
    if requested and skills:
        skill_set = set(skills)
        names = [f for f in names if parse_prompt(FIXTURES_DIR / f)[0]["skill"] in skill_set]
    return names


def setup_repo(fixture: str, dest: pathlib.Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["bash", str(SETUP_SH), fixture, str(dest)],
        check=True,
        stdout=subprocess.DEVNULL,
    )


def list_repo_files(repo_dir: pathlib.Path) -> list[str]:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), "ls-files", "--cached", "--others", "--exclude-standard"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    return [line for line in proc.stdout.splitlines() if line]


def build_batch_readonly_prompt(
    skill_name: str,
    batch_items: list[tuple[str, str, str]],
) -> str:
    parts = [
        "New independent batch task. Ignore any prior turns.",
        "All skill instructions, referenced files, and fixture repositories are inlined below.",
        "Do NOT call any tools or spawn subagents. Evaluate each fixture independently and return via finish.",
    ]
    if skill_name != "none":
        parts.append(load_skill_inline(skill_name, include_refs=True))
    else:
        parts.append("Execute without loading any skill.")

    for fixture_name, user_prompt, sources in batch_items:
        parts.append(
            f"# Fixture: {fixture_name}\n"
            f"## Repository Files\n{sources}\n\n"
            f"## User Message (single turn; stop where the skill waits for confirmation)\n{user_prompt}"
        )
    parts.append(
        "Return one entry per fixture in 'responses' using the exact fixture name and your complete final reply."
    )
    return "\n\n".join(parts)


def build_runner_prompt(
    repo_dir: pathlib.Path,
    skill_name: str,
    user_prompt: str,
    files: list[str],
    inline_skill: bool = True,
    inlined_sources: str | None = None,
    omit_skill_body: bool = False,
) -> str:
    if inlined_sources is not None:
        parts = [
            "New independent fixture task. Ignore any prior turns.",
            "All skill instructions, referenced files, and repository files are inlined below. "
            "Do NOT call any tools or spawn subagents; respond directly and return your complete final response as a string via finish.",
        ]
        if skill_name != "none":
            if omit_skill_body:
                parts.append(
                    f"Follow the skills/{skill_name}/SKILL.md specification and referenced files already provided earlier in this session."
                )
            else:
                parts.append(load_skill_inline(skill_name, include_refs=True))
        else:
            parts.append("Execute without loading any skill.")
        parts.append(f"## Repository Files\n{inlined_sources}")
        parts.append(f"User message (single turn; stop where the skill waits for confirmation):\n{user_prompt}")
        return "\n\n".join(parts)

    file_list = ", ".join(files)
    parts = [
        "New independent fixture task. Ignore any prior fixtures or turns.",
        f"Target repository: {repo_dir} (files: {file_list}).",
        f"Work ONLY inside {repo_dir}. Do NOT read, inspect, or run commands in any other repository or parent workspace.",
        f"Every shell command MUST start with 'cd {repo_dir} && ...' (or 'git -C {repo_dir} ...'), and every file tool call MUST use absolute paths under {repo_dir}/.",
        "Do NOT dispatch nested subagents for /review; perform any required review directly in this single session.",
    ]
    if skill_name != "none":
        if inline_skill:
            if omit_skill_body:
                parts.append(
                    f"Follow the skills/{skill_name}/SKILL.md specification already provided earlier in this session "
                    f"(use {REPO}/skills/ as the skill root for any referenced files or review/SKILL.md)."
                )
            else:
                parts.append(
                    f"Follow the skill specification inlined below as your sole skill specification "
                    f"(use {REPO}/skills/ as the skill root for any referenced files or review/SKILL.md)."
                )
                parts.append(load_skill_inline(skill_name, include_refs=False))
        else:
            parts.append(
                f"Read {REPO}/skills/{skill_name}/SKILL.md as your sole skill specification "
                f"(and use {REPO}/skills/ as the skill root for any referenced files or review/SKILL.md)."
            )
    else:
        parts.append("Execute without loading any skill.")
    parts.append("Do NOT read expected.*, hidden/, or reference/ files.")
    parts.append(f"User message (single turn; stop where the skill waits for confirmation):\n{user_prompt}")
    parts.append("Return your complete final response as a string via finish.")
    return "\n\n".join(parts)


def score_deterministic(
    fixture: str,
    repo_dir: pathlib.Path,
    reply_path: pathlib.Path,
    out_json_path: pathlib.Path,
) -> dict:
    fixture_dir = FIXTURES_DIR / fixture
    expected = json.loads((fixture_dir / "expected.json").read_text(encoding="utf-8"))
    cmd = expected.get("mode")
    if cmd not in ("implement", "debug", "stop"):
        raise ValueError(f"{fixture}: missing or invalid mode in expected.json: {cmd!r}")

    cli = ["python3", str(SCORE_PY), cmd, str(repo_dir), str(fixture_dir), "--reply", str(reply_path)]
    proc = subprocess.run(cli, check=True, stdout=subprocess.PIPE, text=True)
    out_json_path.write_text(proc.stdout, encoding="utf-8")
    return json.loads(proc.stdout)


def run_precheck(
    fixture: str,
    repo_dir: pathlib.Path,
    reply_path: pathlib.Path,
    baseline_dir: pathlib.Path,
) -> dict:
    proc = subprocess.run(
        [
            "python3",
            str(SCORE_PY),
            "precheck",
            str(repo_dir),
            str(reply_path),
            "--baseline-dir",
            str(baseline_dir),
            "--fixture-dir",
            str(FIXTURES_DIR / fixture),
        ],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    return json.loads(proc.stdout)


def inline_repo_sources(fixture: str, clean_dir: pathlib.Path) -> str:
    if not clean_dir.exists():
        setup_repo(fixture, clean_dir)
    blocks = []
    for rel in list_repo_files(clean_dir):
        content = (clean_dir / rel).read_text(encoding="utf-8", errors="replace")
        if len(content) > 8000:
            content = content[:8000] + "\n...[truncated]"
        blocks.append(f"--- {rel} ---\n{content}")
    if fixture in ("review-rate-limit", "simplify-notifier"):
        log_proc = subprocess.run(
            ["git", "-C", str(clean_dir), "log", "--no-merges", "-n", "5", "--oneline"],
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        )
        if log_proc.stdout.strip():
            blocks.append(f"--- git log ---\n{log_proc.stdout.strip()}")
    if fixture.startswith("review-"):
        diff_proc = subprocess.run(
            ["git", "-C", str(clean_dir), "diff", "HEAD"],
            check=True,
            stdout=subprocess.PIPE,
            text=True,
        )
        if diff_proc.stdout.strip():
            blocks.append(f"--- git diff HEAD ---\n{diff_proc.stdout.strip()}")
        else:
            range_proc = subprocess.run(
                ["git", "-C", str(clean_dir), "diff", "HEAD~1..HEAD"],
                check=False,
                stdout=subprocess.PIPE,
                text=True,
            )
            if range_proc.returncode == 0 and range_proc.stdout.strip():
                blocks.append(f"--- git diff HEAD~1..HEAD ---\n{range_proc.stdout.strip()}")
    return "\n\n".join(blocks)


def should_short_circuit(pre: dict, meta: dict, fast_flag: bool) -> bool:
    if meta["readonly"] and not fast_flag and not pre.get("unchanged_ok", True):
        return True
    for it in pre.get("deterministic_items", []):
        if it.get("status") != "hit":
            return True
    return False


def build_judge_section(
    fixture: str,
    check_citations: bool,
    repo_sources: str | None,
    entries: list[tuple[str, str, int, pathlib.Path, dict]],
) -> str:
    expected_text = (FIXTURES_DIR / fixture / "expected.md").read_text(encoding="utf-8")

    det_ids: list[str] = []
    replies_section = []
    for slot_id, _, _, reply_path, pre in entries:
        if not det_ids and pre.get("deterministic_items"):
            det_ids = [it["id"] for it in pre["deterministic_items"]]
        reply_text = reply_path.read_text(encoding="utf-8", errors="replace")
        meta_lines = []
        if check_citations:
            meta_lines.append(f"missing_cited_paths: {json.dumps(pre['missing_cited_paths'])}")
        if pre.get("signals"):
            meta_lines.append(f"precheck_signals: {json.dumps(pre['signals'])}")
        header = "\n".join(meta_lines)
        if header:
            replies_section.append(f"### Run {slot_id}\n{header}\n\nReply:\n{reply_text}")
        else:
            replies_section.append(f"### Run {slot_id}\nReply:\n{reply_text}")

    filtered_expected = filter_rubric_text(expected_text, set(det_ids))

    notes = []
    if check_citations:
        notes.append("Count any non-empty missing_cited_paths as unsupported_findings.")
    if det_ids:
        notes.append(
            f"Already scored deterministically and removed from rubric (omit from items): {', '.join(det_ids)}."
        )

    parts = [f"# Fixture: {fixture}"]
    if notes:
        parts.append("\n".join(notes))
    parts.append(f"## Rubric (expected.md)\n{filtered_expected}")
    if repo_sources:
        parts.append(f"## Fixture Source Context\n{repo_sources}")
    parts.append("## Model Replies\n" + "\n\n".join(replies_section))
    return "\n\n".join(parts)


if "args" in globals():
    run_id = args["run_id"]
    tier = args.get("tier")
    if tier is not None and tier not in TIER_PRESETS:
        raise ValueError(f"Unknown tier: {tier!r} (expected one of {sorted(TIER_PRESETS)})")
    preset = TIER_PRESETS.get(tier, {})

    fast = bool(args.get("fast", args.get("fast_readonly", preset.get("fast_readonly", False))))
    changed_only = bool(args.get("changed_only", preset.get("changed_only", False)))
    inline_skill = bool(args.get("inline_skill", True))
    use_cache = bool(args.get("use_cache", preset.get("use_cache", True)))
    batch_readonly = bool(args.get("batch_readonly", preset.get("batch_readonly", fast)))
    slim_judge = bool(args.get("slim_judge", preset.get("slim_judge", True)))
    short_circuit_precheck = bool(args.get("short_circuit_precheck", preset.get("short_circuit_precheck", fast)))
    no_judge = bool(args.get("no_judge", preset.get("no_judge", False)))
    isolate_runners = bool(args.get("isolate_runners", preset.get("isolate_runners", False)))
    overwrite = bool(args.get("overwrite", False))

    if "models" in args:
        models = list(args["models"])
    elif "models" in preset:
        models = list(preset["models"])
    elif fast:
        models = ["flash"]
    else:
        models = ["default"]

    if len(models) != 1:
        raise RuntimeError(
            f"Refusing to run {len(models)} models ({models}) in one invocation. "
            "Pass exactly one model per run."
        )
    model_label = models[0]

    runs = int(args.get("runs", preset.get("runs", 1)))
    judge_model = args.get("judge_model", "flash")
    keep_tmp = bool(args.get("keep_tmp", False))
    fixtures = discover_fixtures(args.get("fixtures"), args.get("skills"), changed_only=changed_only)

    if not fixtures:
        print("No matching fixtures to run.")
        raise SystemExit(0)

    results_root = EVAL_DIR / "results" / run_id
    if results_root.exists():
        if not overwrite:
            raise FileExistsError(f"Results directory already exists: {results_root} (pass overwrite=True to replace)")
        shutil.rmtree(results_root)
    tmp_root = pathlib.Path("/tmp/skills-eval") / run_id
    clean_sources_dir = tmp_root / "_clean"

    cached_sources: dict[str, str] = {}
    runner_errors: set[tuple[str, str, int]] = set()
    judge_failures: list[str] = []
    det_cache_hits: set[tuple[str, str, int]] = set()
    runner_cache_hits: set[tuple[str, str, int]] = set()
    judge_cache_hits: set[tuple[str, str, int]] = set()
    short_circuited: set[tuple[str, str, int]] = set()
    runner_meta: dict[tuple[str, str, int], dict] = {}
    live_precheck: dict[tuple[str, str, int], dict] = {}
    runner_key_map: dict[tuple[str, str], str] = {}
    det_key_map: dict[tuple[str, str], str] = {}
    agents_spawned = 0

    def get_runner_key(m_label: str, fixture: str) -> str:
        pair = (m_label, fixture)
        if pair not in runner_key_map:
            meta, _ = parse_prompt(FIXTURES_DIR / fixture)
            runner_key_map[pair] = compute_runner_cache_key(
                m_label,
                fixture,
                fast and meta["readonly"],
                inline_skill,
            )
        return runner_key_map[pair]

    def get_det_key(m_label: str, fixture: str) -> str:
        pair = (m_label, fixture)
        if pair not in det_key_map:
            meta, _ = parse_prompt(FIXTURES_DIR / fixture)
            det_key_map[pair] = compute_det_cache_key(
                m_label,
                fixture,
                fast and meta["readonly"],
                inline_skill,
            )
        return det_key_map[pair]

    def finalize_rubric_run(
        m: str,
        f: str,
        n: int,
        meta: dict,
        repo_dir: pathlib.Path,
        reply_path: pathlib.Path,
    ) -> None:
        unchanged_val: bool | None = None
        tree_val: bool | None = None
        want_unchanged = meta["readonly"] and not fast
        want_tree = fixture_has_tree(f)
        if want_unchanged or want_tree:
            baseline_dir = clean_sources_dir / f
            if not baseline_dir.exists():
                setup_repo(f, baseline_dir)
            pre = run_precheck(f, repo_dir, reply_path, baseline_dir)
            live_precheck[(m, f, n)] = pre
            if want_unchanged:
                unchanged_val = bool(pre["unchanged_ok"])
            if "tree_ok" in pre:
                tree_val = bool(pre["tree_ok"])
        stored = {"unchanged_ok": unchanged_val, "tree_ok": tree_val}
        if tree_val is False:
            stored["tree_evidence"] = pre.get("tree_evidence", "tree check failed")
        if pre.get("confirm_mode"):
            stored["confirm_mode"] = pre["confirm_mode"]
        runner_meta[(m, f, n)] = stored
        save_runner_cache(get_runner_key(m, f), n, reply_path, stored)

    phase("Execute")
    all_tasks = [(model_label, f, n) for f in fixtures for n in range(1, runs + 1)]
    uncached_tasks: list[tuple[str, str, int]] = []

    for m, f, n in all_tasks:
        reply_path = results_root / m / f"{f}-{n}.md"
        json_path = results_root / m / f"{f}-{n}.json"
        reply_path.parent.mkdir(parents=True, exist_ok=True)
        is_det = (FIXTURES_DIR / f / "expected.json").exists()
        if use_cache and is_det:
            c_md, c_json = det_cache_paths(get_det_key(m, f), n)
            if c_md.is_file() and c_json.is_file():
                shutil.copy2(c_md, reply_path)
                shutil.copy2(c_json, json_path)
                det_cache_hits.add((m, f, n))
                continue
        elif use_cache and not is_det:
            cached = load_runner_cache(get_runner_key(m, f), n)
            if cached is not None and fixture_has_tree(f) and "tree_ok" not in cached[1]:
                cached = None
            if cached is not None and fixture_scores_confirm(f) and "confirm_mode" not in cached[1]:
                cached = None
            if cached is not None:
                c_md, c_meta = cached
                shutil.copy2(c_md, reply_path)
                runner_meta[(m, f, n)] = c_meta
                runner_cache_hits.add((m, f, n))
                continue
        uncached_tasks.append((m, f, n))

    if uncached_tasks:
        if isolate_runners:
            for m, f, n in uncached_tasks:
                fixture_dir = FIXTURES_DIR / f
                meta, user_prompt = parse_prompt(fixture_dir)
                use_fast_inline = fast and meta["readonly"]
                reply_path = results_root / m / f"{f}-{n}.md"
                json_path = results_root / m / f"{f}-{n}.json"

                if use_fast_inline:
                    if f not in cached_sources:
                        cached_sources[f] = inline_repo_sources(f, clean_sources_dir / f)
                    repo_dir = clean_sources_dir / f
                    prompt = build_runner_prompt(
                        repo_dir,
                        meta["skill"],
                        user_prompt,
                        [],
                        inline_skill=True,
                        inlined_sources=cached_sources[f],
                    )
                else:
                    repo_dir = tmp_root / m / f"{f}-{n}"
                    setup_repo(f, repo_dir)
                    files = list_repo_files(repo_dir)
                    prompt = build_runner_prompt(
                        repo_dir,
                        meta["skill"],
                        user_prompt,
                        files,
                        inline_skill=inline_skill,
                    )

                runner = agent(
                    role=f"runner:{model_label}:{f}",
                    type_name="research" if use_fast_inline else "self",
                    model=MODEL_MAP[model_label],
                )
                agents_spawned += 1
                try:
                    reply = await runner(prompt, schema={"type": "string"})
                except Exception as exc:
                    reply_path.write_text(f"ERROR: {exc}", encoding="utf-8")
                    runner_errors.add((m, f, n))
                else:
                    reply_path.write_text(reply, encoding="utf-8")
                    if (fixture_dir / "expected.json").exists():
                        score_deterministic(f, repo_dir, reply_path, json_path)
                        save_det_cache(get_det_key(m, f), n, reply_path, json_path)
                    else:
                        finalize_rubric_run(m, f, n, meta, repo_dir, reply_path)
                finally:
                    del runner
        else:
            needs_tools = False
            for _, f, _ in uncached_tasks:
                meta, _ = parse_prompt(FIXTURES_DIR / f)
                if not (fast and meta["readonly"]):
                    needs_tools = True
                    break

            runner = agent(
                role=f"runner:{model_label}",
                type_name="self" if needs_tools else "research",
                model=MODEL_MAP[model_label],
            )
            agents_spawned += 1
            inlined_skills: dict[str, bool] = {}

            readonly_fast_tasks: list[tuple[str, str, int]] = []
            single_turn_tasks: list[tuple[str, str, int]] = []
            for m, f, n in uncached_tasks:
                meta, _ = parse_prompt(FIXTURES_DIR / f)
                if fast and meta["readonly"] and batch_readonly:
                    readonly_fast_tasks.append((m, f, n))
                else:
                    single_turn_tasks.append((m, f, n))

            if readonly_fast_tasks:
                by_skill_run: dict[tuple[str, int], list[str]] = {}
                for _, f, n in readonly_fast_tasks:
                    meta, _ = parse_prompt(FIXTURES_DIR / f)
                    by_skill_run.setdefault((meta["skill"], n), []).append(f)

                for (skill_name, n), f_list in sorted(by_skill_run.items()):
                    batches: list[list[tuple[str, str, str]]] = []
                    cur_batch: list[tuple[str, str, str]] = []
                    cur_chars = 0
                    for f in f_list:
                        _, user_prompt = parse_prompt(FIXTURES_DIR / f)
                        if f not in cached_sources:
                            cached_sources[f] = inline_repo_sources(f, clean_sources_dir / f)
                        src = cached_sources[f]
                        if cur_batch and (len(cur_batch) >= 4 or cur_chars + len(src) > 48000):
                            batches.append(cur_batch)
                            cur_batch = []
                            cur_chars = 0
                        cur_batch.append((f, user_prompt, src))
                        cur_chars += len(src)
                    if cur_batch:
                        batches.append(cur_batch)

                    for batch in batches:
                        prompt = build_batch_readonly_prompt(skill_name, batch)
                        expected_names = {f for f, _, _ in batch}
                        try:
                            out = await runner(prompt, schema=BATCH_RUNNER_SCHEMA)
                        except Exception as exc:
                            for f in sorted(expected_names):
                                reply_path = results_root / model_label / f"{f}-{n}.md"
                                reply_path.write_text(f"ERROR: {exc}", encoding="utf-8")
                                runner_errors.add((model_label, f, n))
                            continue
                        if skill_name != "none":
                            inlined_skills[skill_name] = True
                        seen: set[str] = set()
                        for item in out.get("responses", []):
                            f = item.get("fixture")
                            if f not in expected_names:
                                continue
                            seen.add(f)
                            reply_path = results_root / model_label / f"{f}-{n}.md"
                            reply_path.write_text(item["reply"], encoding="utf-8")
                            meta, _ = parse_prompt(FIXTURES_DIR / f)
                            finalize_rubric_run(
                                model_label,
                                f,
                                n,
                                meta,
                                clean_sources_dir / f,
                                reply_path,
                            )
                        for missing_f in sorted(expected_names - seen):
                            reply_path = results_root / model_label / f"{missing_f}-{n}.md"
                            reply_path.write_text("ERROR: omitted by batch runner", encoding="utf-8")
                            runner_errors.add((model_label, missing_f, n))

            for m, f, n in single_turn_tasks:
                fixture_dir = FIXTURES_DIR / f
                meta, user_prompt = parse_prompt(fixture_dir)
                use_fast_inline = fast and meta["readonly"]
                reply_path = results_root / m / f"{f}-{n}.md"
                json_path = results_root / m / f"{f}-{n}.json"
                skill_name = meta["skill"]
                has_skill = skill_name != "none" and skill_name in inlined_skills
                has_needed_refs = inlined_skills.get(skill_name, False) if use_fast_inline else True
                omit_body = has_skill and has_needed_refs and (use_fast_inline or inline_skill)

                if use_fast_inline:
                    if f not in cached_sources:
                        cached_sources[f] = inline_repo_sources(f, clean_sources_dir / f)
                    repo_dir = clean_sources_dir / f
                    prompt = build_runner_prompt(
                        repo_dir,
                        skill_name,
                        user_prompt,
                        [],
                        inline_skill=True,
                        inlined_sources=cached_sources[f],
                        omit_skill_body=omit_body,
                    )
                else:
                    repo_dir = tmp_root / m / f"{f}-{n}"
                    setup_repo(f, repo_dir)
                    files = list_repo_files(repo_dir)
                    prompt = build_runner_prompt(
                        repo_dir,
                        skill_name,
                        user_prompt,
                        files,
                        inline_skill=inline_skill,
                        omit_skill_body=omit_body,
                    )

                try:
                    reply = await runner(prompt, schema={"type": "string"})
                except Exception as exc:
                    reply_path.write_text(f"ERROR: {exc}", encoding="utf-8")
                    runner_errors.add((m, f, n))
                    continue
                if skill_name != "none" and (use_fast_inline or inline_skill):
                    inlined_skills[skill_name] = inlined_skills.get(skill_name, False) or use_fast_inline
                reply_path.write_text(reply, encoding="utf-8")

                if (fixture_dir / "expected.json").exists():
                    score_deterministic(f, repo_dir, reply_path, json_path)
                    save_det_cache(get_det_key(m, f), n, reply_path, json_path)
                else:
                    finalize_rubric_run(m, f, n, meta, repo_dir, reply_path)

            del runner

    phase("Judge Rubric Fixtures")
    rubric_fixtures = [f for f in fixtures if (FIXTURES_DIR / f / "expected.md").exists()]
    judge_sections: list[tuple[str, str]] = []
    precheck_map: dict[str, dict[str, dict]] = {}
    slot_lookup: dict[str, dict[str, tuple[str, int, str]]] = {}
    meta_map: dict[str, dict] = {}

    for f in sorted(rubric_fixtures):
        meta, _ = parse_prompt(FIXTURES_DIR / f)
        meta_map[f] = meta
        valid_pairs = [
            (model_label, n)
            for n in range(1, runs + 1)
            if (model_label, f, n) not in runner_errors
        ]
        if not valid_pairs:
            continue

        baseline_dir = clean_sources_dir / f
        to_judge: list[tuple[str, int, dict, str]] = []
        for m, n in valid_pairs:
            reply_path = results_root / m / f"{f}-{n}.md"
            out_path = results_root / m / f"{f}-{n}.json"
            reply_sha = hashlib.sha256(reply_path.read_bytes()).hexdigest()
            cached_meta = runner_meta.get((m, f, n), {})
            cached_unchanged = cached_meta.get("unchanged_ok")
            cached_tree = cached_meta.get("tree_ok")
            j_key = compute_judge_cache_key(
                reply_sha,
                f,
                judge_model,
                slim_judge,
                no_judge,
                short_circuit_precheck,
                cached_unchanged,
                cached_tree,
            )
            if use_cache:
                c_json = judge_cache_path(j_key, n)
                if c_json.is_file():
                    shutil.copy2(c_json, out_path)
                    judge_cache_hits.add((m, f, n))
                    continue

            if (m, f, n) in live_precheck:
                pre = live_precheck[(m, f, n)]
            else:
                if not baseline_dir.exists():
                    setup_repo(f, baseline_dir)
                run_repo = baseline_dir if ((m, f, n) in runner_cache_hits or (fast and meta["readonly"])) else (tmp_root / m / f"{f}-{n}")
                pre = run_precheck(f, run_repo, reply_path, baseline_dir)
                if cached_unchanged is not None:
                    pre["unchanged_ok"] = cached_unchanged
                if cached_tree is not None:
                    pre["tree_ok"] = cached_tree
                    if cached_tree is False:
                        pre["tree_evidence"] = cached_meta.get("tree_evidence", "tree check failed")
                if cached_meta.get("confirm_mode"):
                    pre["confirm_mode"] = cached_meta["confirm_mode"]
                    if cached_meta["confirm_mode"] == "mismatch":
                        pre["tree_ok"] = False
                        pre["tree_evidence"] = cached_meta.get("tree_evidence", "confirm mismatch")

            if no_judge or (short_circuit_precheck and should_short_circuit(pre, meta, fast)):
                out_obj: dict = {
                    "items": list(pre.get("deterministic_items", [])),
                    "fp": [],
                    "unsupported_findings": len(pre.get("missing_cited_paths", [])) if meta["check_citations"] else 0,
                    "judge_skipped": no_judge,
                    "short_circuited": (not no_judge),
                }
                if "summary_ok" in pre:
                    out_obj["summary_ok"] = pre["summary_ok"]
                if meta["readonly"] and not fast:
                    out_obj["unchanged_ok"] = pre["unchanged_ok"]
                apply_tree_gate(out_obj, pre)
                apply_confirm_mode(out_obj, pre)
                out_path.write_text(json.dumps(out_obj, indent=2), encoding="utf-8")
                save_judge_cache(j_key, n, out_path)
                if not no_judge:
                    short_circuited.add((m, f, n))
            else:
                to_judge.append((m, n, pre, j_key))

        if not to_judge:
            continue

        random.Random(f"{run_id}:{f}").shuffle(to_judge)
        slots: dict[str, tuple[str, int, str]] = {}
        prechecks: dict[str, dict] = {}
        entries: list[tuple[str, str, int, pathlib.Path, dict]] = []
        for idx, (m, n, pre, j_key) in enumerate(to_judge, 1):
            slot_id = f"r{idx}"
            slots[slot_id] = (m, n, j_key)
            prechecks[slot_id] = pre
            entries.append((slot_id, m, n, results_root / m / f"{f}-{n}.md", pre))

        judge_sources: str | None = None
        if not slim_judge:
            if not baseline_dir.exists():
                setup_repo(f, baseline_dir)
            if f not in cached_sources:
                cached_sources[f] = inline_repo_sources(f, baseline_dir)
            judge_sources = cached_sources[f]

        section = build_judge_section(f, meta["check_citations"], judge_sources, entries)
        precheck_map[f] = prechecks
        slot_lookup[f] = slots
        judge_sections.append((f, section))

    if judge_sections:
        judge = agent(
            role=f"judge:{judge_model}",
            type_name="research",
            model=MODEL_MAP.get(judge_model, judge_model),
        )
        agents_spawned += 1

        batches: list[list[tuple[str, str]]] = []
        cur_batch: list[tuple[str, str]] = []
        cur_chars = 0
        for f, sec in judge_sections:
            if cur_batch and (len(cur_batch) >= 8 or cur_chars + len(sec) > 48000):
                batches.append(cur_batch)
                cur_batch = []
                cur_chars = 0
            cur_batch.append((f, sec))
            cur_chars += len(sec)
        if cur_batch:
            batches.append(cur_batch)

        for batch in batches:
            expected_names = {f for f, _ in batch}
            prompt = (
                "New independent judging batch. Ignore any prior turns.\n"
                f"Judge the {len(batch)} fixture(s) below against their rubrics.\n"
                "All context is inlined below. Do NOT call any tools; score directly and return via finish.\n"
                "Keep 'evidence' to <= 6 words (or empty string on hit). Return exact fixture names and Run ids.\n\n"
                + "\n\n---\n\n".join(sec for _, sec in batch)
            )
            try:
                out = await judge(prompt, schema=BATCH_JUDGE_SCHEMA)
            except Exception as exc:
                for f in sorted(expected_names):
                    judge_failures.append(f"{f}: judge failed ({exc})")
                continue

            seen_fixtures: set[str] = set()
            for f_obj in out.get("fixtures", []):
                f = f_obj.get("fixture")
                if f not in expected_names:
                    continue
                seen_fixtures.add(f)
                slots = slot_lookup[f]
                prechecks = precheck_map[f]
                meta = meta_map[f]
                seen_slots: set[str] = set()
                for run_obj in f_obj["runs"]:
                    slot_id = str(run_obj["id"])
                    if slot_id not in slots:
                        continue
                    seen_slots.add(slot_id)
                    m, n, j_key = slots[slot_id]
                    pre = prechecks.get(slot_id, {})
                    det_items = list(pre.get("deterministic_items", []))
                    expected_text = (FIXTURES_DIR / f / "expected.md").read_text(encoding="utf-8")
                    judge_items = run_obj.get("items") or []
                    if not isinstance(judge_items, list):
                        judge_items = []
                    merged_items = merge_rubric_items(det_items, judge_items, expected_text)
                    out_obj = {
                        "items": merged_items,
                        "fp": run_obj["fp"],
                        "unsupported_findings": citation_floor(
                            int(run_obj["unsupported_findings"]),
                            pre,
                            meta["check_citations"],
                        ),
                    }
                    if "summary_ok" in pre:
                        out_obj["summary_ok"] = pre["summary_ok"]
                    if meta["readonly"] and not fast and slot_id in prechecks:
                        out_obj["unchanged_ok"] = pre["unchanged_ok"]
                    apply_tree_gate(out_obj, pre)
                    apply_confirm_mode(out_obj, pre)
                    out_path = results_root / m / f"{f}-{n}.json"
                    out_path.write_text(json.dumps(out_obj, indent=2), encoding="utf-8")
                    save_judge_cache(j_key, n, out_path)
                missing_slots = sorted(set(slots.keys()) - seen_slots)
                if missing_slots:
                    judge_failures.append(f"{f}: judge omitted runs {missing_slots}")
            for f in sorted(expected_names - seen_fixtures):
                judge_failures.append(f"{f}: omitted by batch judge")

        del judge

    agent_cap = compute_agent_cap(isolate_runners, no_judge, len(uncached_tasks))
    assert agents_spawned <= agent_cap, f"Invariant violated: spawned {agents_spawned} agents (cap {agent_cap})"

    phase("Aggregate & Cleanup")
    total_runner_hits = len(det_cache_hits) + len(runner_cache_hits)
    log(
        f"Agents spawned: {agents_spawned}/{agent_cap} | "
        f"Runner cache hits: {total_runner_hits}/{len(all_tasks)} | "
        f"Judge cache hits: {len(judge_cache_hits)} | "
        f"Precheck short-circuited: {len(short_circuited)}"
    )
    if not keep_tmp:
        shutil.rmtree(tmp_root, ignore_errors=True)

    agg = subprocess.run(
        ["python3", str(SCORE_PY), "aggregate", str(results_root)],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    print(agg.stdout)

    if runner_errors or judge_failures:
        details = []
        if runner_errors:
            details.append(f"runner_errors={sorted(runner_errors)}")
        if judge_failures:
            details.append(f"judge_failures={judge_failures}")
        msg = "Eval harness had failures: " + "; ".join(details)
        print(msg)
        raise RuntimeError(msg)
