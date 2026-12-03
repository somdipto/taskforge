"""Track 1 pipeline: feature tasks for pallets/click in Harbor 0.25.x format."""
import difflib
import json
import os
import re
import shutil
import subprocess
import tempfile

from . import llm, repo_tools

CLICK_REPO = os.path.join(os.path.dirname(__file__), "..", "base-repos", "click")
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
CLICK_TAG = "8.5.1"
UPSTREAM = "https://github.com/pallets/click"

CATEGORIES = [
    "new parameter type or type validation feature",
    "new decorator or option-declaration helper",
    "help output / usage formatting feature",
    "shell completion enhancement",
    "prompting and user interaction feature",
    "command grouping or aliasing feature",
    "option constraints and interdependencies",
    "testing helpers for CLI apps",
]

CORE_MODULES = ["src/click/core.py", "src/click/types.py", "src/click/decorators.py",
                "src/click/formatting.py", "src/click/parser.py", "src/click/termui.py",
                "src/click/testing.py", "src/click/shell_completion.py", "src/click/utils.py"]
INIT = "src/click/__init__.py"


def _read(path, limit=9000):
    full = os.path.join(CLICK_REPO, path)
    with open(full, errors="replace") as f:
        return f.read()[:limit]


def propose(category: str, avoid: list) -> dict:
    tree = subprocess.run(["git", "ls-files"], cwd=CLICK_REPO, capture_output=True, text=True).stdout
    sources = "\n\n".join(f"### {p}\n```python\n{_read(p)}\n```" for p in CORE_MODULES[:5])
    avoid_txt = "; ".join(avoid) if avoid else "none"
    prompt = f"""You design feature-development tasks for the `click` Python CLI library (version {CLICK_TAG}).

REPO FILES:
{tree[:4000]}

KEY SOURCES (truncated):
{sources}

Invent ONE realistic NEW FEATURE for click in the area of: {category}.

Hard rules:
- It must NOT already exist in click {CLICK_TAG} (check the sources above carefully).
- It is a feature, NOT a bug fix. It must not rename or reword an existing feature.
- Scope: implementable in 1-2 files, verifiable by pytest unit tests using click's testing helpers.
- Public API style must match click's conventions (decorators, ParamType subclasses, Context methods, etc).

Return JSON:
{{"title": str, "summary": str, "requirements": [str, ...], "acceptance_criteria": [str, ...],
 "target_files": [str, ...], "difficulty": "easy"|"medium"|"hard", "category": str,
 "new_public_names": [str, ...]}}"""
    return llm.complete_json(prompt)


def check_not_upstream(task: dict) -> tuple:
    """Grep base repo for the proposed public names. Returns (ok, found)."""
    found = []
    for name in task.get("new_public_names", []):
        name = name.strip("(). ")
        if not name or len(name) < 4:
            continue
        r = subprocess.run(["git", "grep", "-l", name], cwd=CLICK_REPO, capture_output=True, text=True)
        if r.stdout.strip():
            found.append(name)
    return (not found, found)


def solve(task: dict, feedback: str = None) -> dict:
    files = sorted(set(task["target_files"]) & set(CORE_MODULES)) or task["target_files"][:2]
    srcs = {p: _read(p, 55000) for p in files}
    init_src = _read(INIT, 30000)
    sources = "\n\n".join(f"### {p}\n```python\n{c}\n```" for p, c in srcs.items())
    sources += f"\n\n### {INIT} (for export wiring only - add an import line, change nothing else)\n```python\n{init_src}\n```"
    fb = f"\nREVISION REQUIRED - fix these problems with your previous answer: {feedback}\n" if feedback else ""
    prompt = f"""You are a senior Python engineer implementing a new feature in the `click` library (v{CLICK_TAG}).{fb}

TASK: {task['title']}
SUMMARY: {task['summary']}
REQUIREMENTS:
{json.dumps(task['requirements'], indent=2)}
ACCEPTANCE CRITERIA:
{json.dumps(task['acceptance_criteria'], indent=2)}

CURRENT SOURCES OF FILES TO CHANGE:
{sources}

Implement the feature as a list of surgical EDITS. Do NOT rewrite whole files.

Each edit:
- "path": one of the files above
- "op": "insert_before" | "insert_after" | "replace"
- "anchor": an EXACT verbatim slice of the current file (copy it character-for-character,
  including indentation; 1-6 lines; must be unique in that file). For "replace" this is
  the text to replace; for inserts the new code goes immediately before/after it.
- "content": the new code (for "replace": the replacement; for inserts: the inserted code).

Rules:
- Prefer adding a new class/function right before the next top-level definition, and
  small "replace" edits for wiring (imports, exports).
- Users must reach the new public API as click.<Name>. Add the matching export line to
  src/click/__init__.py mirroring the existing `from .types import X as X` style, as one
  of your edits.
- Keep every existing public API intact. Standard library only. Match click's style.

Return JSON: {{"edits": [{{"path": str, "op": str, "anchor": str, "content": str}}, ...],
"notes": str}}"""
    out = llm.complete_json(prompt, temperature=0.3)
    out["changes"] = apply_edits(out.get("edits", []))
    return out


def apply_edits(edits: list) -> dict:
    """Materialize anchored edits into full new file contents."""
    bufs = {}
    for e in edits:
        path, op = e["path"], e["op"]
        if path not in bufs:
            with open(os.path.join(CLICK_REPO, path), errors="replace") as f:
                bufs[path] = f.read()
        buf = bufs[path]
        anchor, content = e["anchor"], e["content"]
        n = buf.count(anchor)
        if n != 1:
            raise ValueError(f"anchor occurs {n}x in {path} (need exactly 1): {anchor[:80]!r}")
        if op == "replace":
            bufs[path] = buf.replace(anchor, content, 1)
        elif op == "insert_before":
            bufs[path] = buf.replace(anchor, content.rstrip("\n") + "\n\n\n" + anchor, 1)
        elif op == "insert_after":
            bufs[path] = buf.replace(anchor, anchor + "\n\n\n" + content, 1)
        else:
            raise ValueError(f"bad op {op!r}")
    return bufs


def write_tests(task: dict, changes: dict) -> dict:
    base_src = "\n\n".join(f"### {p}\n```python\n{_read(p, 8000)}\n```" for p in list(changes)[:2])
    prompt = f"""You are a senior QA engineer. Write a pytest suite for a NEW feature in the `click` library (v{CLICK_TAG}).

TASK: {task['title']}
REQUIREMENTS:
{json.dumps(task['requirements'], indent=2)}
ACCEPTANCE CRITERIA:
{json.dumps(task['acceptance_criteria'], indent=2)}

BASE SOURCES (before the feature):
{base_src}

REFERENCE IMPLEMENTATION (full new file contents):
{json.dumps(changes, indent=2)[:14000]}

click's own tests use click.testing.CliRunner. Write tests that:
- import from click (e.g. `import click`, `from click.testing import CliRunner`),
- cover every acceptance criterion plus 2+ edge cases,
- FAIL against the base sources and PASS against the reference implementation,
- use only pytest + click's public API + stdlib.

CliRunner semantics (get these right):
- CliRunner.invoke uses standalone_mode=True: click.UsageError and other ClickException
  subclasses raised inside a command are caught by click, printed to output, and become
  result.exit_code == 2 (or the exception's exit_code); result.exception is SystemExit.
  Assert exit_code and output text in CliRunner tests, never isinstance(result.exception, ...).
- To assert the exception type itself, use pytest.raises with standalone_mode=False.

Return JSON: {{"test_file": "full content of test_feature.py", "checks": [str, ...]}}"""
    return llm.complete_json(prompt, temperature=0.3)


def make_patch(changes: dict) -> str:
    """Unified diff of changes vs the base repo, a/ b/ prefixed for git apply."""
    out = []
    for path, new in sorted(changes.items()):
        with open(os.path.join(CLICK_REPO, path), errors="replace") as f:
            old = f.read()
        diff = difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                    fromfile=f"a/{path}", tofile=f"b/{path}")
        out.append("".join(diff))
    return "\n".join(out)


def regression_ids(changed_files: list, cap: int = 600) -> list:
    """Existing test ids from test files related to the changed modules (+ core)."""
    module_names = {os.path.basename(f).replace(".py", "") for f in changed_files}
    candidates = set()
    tdir = os.path.join(CLICK_REPO, "tests")
    for fn in os.listdir(tdir):
        if not fn.startswith("test_") or not fn.endswith(".py"):
            continue
        stem = fn[5:-3]
        if stem in module_names or stem in ("core", "basic", "commands", "options", "arguments", "testing"):
            candidates.add(os.path.join("tests", fn))
    if not candidates:
        candidates = {"tests/test_options.py", "tests/test_commands.py"}
    ids = []
    for tf in sorted(candidates):
        r = subprocess.run(["python3", "-m", "pytest", tf, "--collect-only", "-q", "-p", "no:cacheprovider"],
                           cwd=CLICK_REPO, capture_output=True, text=True,
                           env={**os.environ, "PYTHONPATH": os.path.join(CLICK_REPO, "src")})
        for line in r.stdout.splitlines():
            line = line.strip()
            if line.startswith("tests/") and "::" in line:
                ids.append(line)
    return ids[:cap]


def build_package(task: dict, changes: dict, tests: dict, slug: str, out_root: str) -> str:
    tdir = os.path.join(out_root, slug)
    os.makedirs(os.path.join(tdir, "environment"), exist_ok=True)
    os.makedirs(os.path.join(tdir, "solution"), exist_ok=True)
    os.makedirs(os.path.join(tdir, "tests"), exist_ok=True)

    with open(os.path.join(tdir, "instruction.md"), "w") as f:
        f.write(f"# {task['title']}\n\n{task['summary']}\n\n")
        f.write("You are working in a checkout of the `click` library at "
                f"commit {BASE_COMMIT} (tag {CLICK_TAG}). The repo is at /repo and installed editable.\n\n")
        f.write("## Requirements\n")
        f.writelines(f"- {r}\n" for r in task["requirements"])
        f.write("\n## Acceptance criteria\n")
        f.writelines(f"- {a}\n" for a in task["acceptance_criteria"])
        f.write("\nImplement the feature in the repository so the new tests pass and all existing tests keep passing.\n")

    with open(os.path.join(tdir, "task.toml"), "w") as f:
        f.write(f'''version = "1.0"

[metadata]
author_name = "Somdipto Nandy"
author_email = "somdiptonandy@gmail.com"
difficulty_explanation = {json.dumps(task["difficulty"] + " feature task generated from click " + CLICK_TAG)}
category = "software-engineering"
tags = ["python", "click", "cli", "feature-development"]
repository = "{UPSTREAM}"
base_commit = "{BASE_COMMIT}"
base_tag = "{CLICK_TAG}"
license = "BSD-3-Clause"
generated_by = "taskforge"

[verifier]
timeout_sec = 600.0

[agent]
timeout_sec = 1800.0

[environment]
build_timeout_sec = 900.0
''')

    with open(os.path.join(tdir, "environment", "Dockerfile"), "w") as f:
        f.write(f'''FROM python:3.12-slim
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
WORKDIR /repo
RUN git clone {UPSTREAM} . && git checkout {BASE_COMMIT}
RUN pip install --no-cache-dir -e . pytest
''')

    patch = make_patch(changes)
    with open(os.path.join(tdir, "solution", "patch.diff"), "w") as f:
        f.write(patch + "\n")
    with open(os.path.join(tdir, "solution", "solve.sh"), "w") as f:
        f.write("#!/bin/bash\nset -e\ncd /repo\ngit apply /solution/patch.diff\n")
    os.chmod(os.path.join(tdir, "solution", "solve.sh"), 0o755)

    with open(os.path.join(tdir, "tests", "test_feature.py"), "w") as f:
        f.write(tests["test_file"])
    reg_ids = regression_ids(list(changes))
    with open(os.path.join(tdir, "tests", "pass_to_pass.json"), "w") as f:
        json.dump(reg_ids, f, indent=1)
    # fail_to_pass filled after local validation records the real node ids
    with open(os.path.join(tdir, "tests", "test.sh"), "w") as f:
        f.write(TEST_SH)
    os.chmod(os.path.join(tdir, "tests", "test.sh"), 0o755)
    return tdir


TEST_SH = r'''#!/bin/bash
# Harbor verifier: SWE-bench-style reward.
# reward = 0.0 if any pass_to_pass test fails;
# reward = 1.0 if all fail_to_pass tests pass; else fraction of passing feature tests.
set -u
cd /repo
mkdir -p /logs/verifier
cp /tests/test_feature.py /repo/tests/test_feature_generated.py

FEATURES=$(python3 -c "import json;print(' '.join(json.load(open('/tests/fail_to_pass.json'))))")
REG=$(python3 -c "import json;print(' '.join(json.load(open('/tests/pass_to_pass.json'))))")

# regression gate
python -m pytest $REG -q --tb=no -p no:cacheprovider > /tmp/reg.log 2>&1
if [ $? -ne 0 ]; then
  echo 0 > /logs/verifier/reward.txt
  echo "regression failure" >> /logs/verifier/detail.txt
  exit 0
fi

# feature tests, one by one for a fractional reward
TOTAL=0; PASS=0
for t in $FEATURES; do
  TOTAL=$((TOTAL+1))
  python -m pytest "$t" -q --tb=no -p no:cacheprovider > /tmp/feat.log 2>&1 && PASS=$((PASS+1))
done
if [ "$TOTAL" -eq 0 ]; then echo 0 > /logs/verifier/reward.txt; exit 0; fi
python3 -c "print($PASS / $TOTAL)" > /logs/verifier/reward.txt
'''
