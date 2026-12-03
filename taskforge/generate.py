"""Task generation pipeline: analyze -> propose -> solve -> test -> validate."""
import json
import os
import re

from . import llm, repo_tools, validate

CATEGORIES = [
    "discount and coupon pricing rules",
    "inventory and stock edge cases",
    "order lifecycle and cancellations",
    "cart behaviour and limits",
    "catalog search and filtering",
    "tax and invoice calculations",
    "shipping cost rules",
    "refund and return flows",
    "loyalty points",
    "bundles and multi-item offers",
]


def propose_task(files: dict, category: str, avoid: list) -> dict:
    tree = repo_tools.render_tree(files)
    sources = "\n\n".join(
        f"### {p}\n```\n{c[:6000]}\n```" for p, c in sorted(files.items())
        if p.endswith(".py") and "/tests/" not in f"/{p}"
    )
    avoid_txt = "; ".join(avoid) if avoid else "none"
    prompt = f"""You are a senior engineering manager designing a realistic software development task
that will be used to evaluate an AI coding system.

Here is the codebase it extends:
FILES:
{tree}

SOURCES:
{sources}

Invent ONE realistic feature task in the area of: {category}.
Do NOT reuse these already-generated task titles: {avoid_txt}.

The task must:
- be the kind of thing a product manager would really ask for,
- require changing or adding code in 1-3 files,
- be verifiable by unit tests,
- NOT require network, databases, or third-party packages beyond the Python standard library.

Return JSON:
{{"title": str, "summary": str, "requirements": [str, ...],
  "acceptance_criteria": [str, ...], "target_files": [str, ...],
  "difficulty": "easy"|"medium"|"hard", "category": str}}"""
    return llm.complete_json(prompt)


def solve_task(files: dict, task: dict) -> dict:
    sources = "\n\n".join(
        f"### {p}\n```\n{c[:6000]}\n```" for p, c in sorted(files.items())
        if p.endswith(".py") and "/tests/" not in f"/{p}"
    )
    prompt = f"""You are a senior Python engineer. Implement this feature in the given codebase.

TASK: {task['title']}
SUMMARY: {task['summary']}
REQUIREMENTS:
{json.dumps(task['requirements'], indent=2)}
ACCEPTANCE CRITERIA:
{json.dumps(task['acceptance_criteria'], indent=2)}

CODEBASE SOURCES:
{sources}

Rules:
- Return the COMPLETE new content of every file you create or modify.
- Keep the existing public API working unless the task says otherwise.
- Standard library only. Keep code clean and idiomatic.

Return JSON: {{"changes": {{"path/relative/to/repo": "full file content", ...}},
"notes": str}}"""
    out = llm.complete_json(prompt, temperature=0.3)
    return out


def write_tests(files: dict, task: dict, solution_changes: dict) -> dict:
    sources = "\n\n".join(
        f"### {p}\n```\n{c[:6000]}\n```" for p, c in sorted(files.items())
        if p.endswith(".py") and "/tests/" not in f"/{p}"
    )
    prompt = f"""You are a senior QA engineer. Write pytest tests that verify this feature.

TASK: {task['title']}
REQUIREMENTS:
{json.dumps(task['requirements'], indent=2)}
ACCEPTANCE CRITERIA:
{json.dumps(task['acceptance_criteria'], indent=2)}

EXISTING SOURCES (pre-change):
{sources}

REFERENCE SOLUTION (the implementation the tests must accept):
{json.dumps(solution_changes, indent=2)[:9000]}

Rules:
- Tests live in tests/ and import the package the same way the existing tests do.
- Cover every acceptance criterion at least once, plus 2+ edge cases.
- Tests must FAIL on the pre-change codebase and PASS on the reference solution.
- Standard library + pytest only.

Return JSON: {{"test_files": {{"tests/test_xxx.py": "full content", ...}}, "checks": [str, ...]}}"""
    return llm.complete_json(prompt, temperature=0.3)


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:48] or "task"


def generate_one(repo_root: str, category: str, out_dir: str, avoid: list) -> dict:
    files = repo_tools.snapshot_files(repo_root)
    task = propose_task(files, category, avoid)
    tid = slugify(task["title"])
    tdir = os.path.join(out_dir, tid)
    os.makedirs(tdir, exist_ok=True)

    solution = solve_task(files, task)
    tests = write_tests(files, task, solution["changes"])

    # validate: base + tests must fail; base + solution + tests must pass
    base = repo_tools.copy_repo(repo_root)
    repo_tools.apply_changes(base, tests["test_files"])
    base_res = validate.run_pytest(base)

    sol = repo_tools.copy_repo(repo_root)
    repo_tools.apply_changes(sol, solution["changes"])
    repo_tools.apply_changes(sol, tests["test_files"])
    sol_res = validate.run_pytest(sol)

    discriminating = (not base_res["passed"]) and sol_res["passed"]

    with open(os.path.join(tdir, "task.json"), "w") as f:
        json.dump(task, f, indent=2)
    with open(os.path.join(tdir, "requirements.md"), "w") as f:
        f.write(f"# {task['title']}\n\n{task['summary']}\n\n## Requirements\n")
        f.writelines(f"- {r}\n" for r in task["requirements"])
        f.write("\n## Acceptance criteria\n")
        f.writelines(f"- {a}\n" for a in task["acceptance_criteria"])
    with open(os.path.join(tdir, "solution.json"), "w") as f:
        json.dump(solution, f, indent=2)
    with open(os.path.join(tdir, "tests.json"), "w") as f:
        json.dump(tests, f, indent=2)
    with open(os.path.join(tdir, "validation.json"), "w") as f:
        json.dump({
            "discriminating": discriminating,
            "base_run": {"passed": base_res["passed"], "summary": base_res["summary"]},
            "solution_run": {"passed": sol_res["passed"], "summary": sol_res["summary"]},
        }, f, indent=2)

    return {"id": tid, "task": task, "discriminating": discriminating,
            "base_summary": base_res["summary"], "solution_summary": sol_res["summary"]}
