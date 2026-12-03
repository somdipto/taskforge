"""Aggregate evidence/run* into report.md + results.json."""
import argparse
import json
import os


def build(run_dir: str) -> dict:
    tasks = []
    for name in sorted(os.listdir(run_dir)):
        tdir = os.path.join(run_dir, name)
        if not (os.path.isdir(tdir) and os.path.exists(os.path.join(tdir, "validation.json"))):
            continue
        with open(os.path.join(tdir, "task.json")) as f:
            task = json.load(f)
        with open(os.path.join(tdir, "validation.json")) as f:
            val = json.load(f)
        with open(os.path.join(tdir, "solution.json")) as f:
            sol = json.load(f)
        with open(os.path.join(tdir, "tests.json")) as f:
            tests = json.load(f)
        n_tests = sum(c.count("\ndef test_") + 1 for c in tests["test_files"].values())
        tasks.append({
            "id": name, "title": task["title"], "category": task["category"],
            "difficulty": task["difficulty"],
            "files_changed": sorted(sol["changes"]),
            "n_tests": n_tests,
            "discriminating": val["discriminating"],
            "base_summary": val["base_run"]["summary"],
            "solution_summary": val["solution_run"]["summary"],
        })
    disc = sum(1 for t in tasks if t["discriminating"])
    files_touched = sorted({f for t in tasks for f in t["files_changed"]})
    return {
        "total": len(tasks), "discriminating": disc,
        "categories": sorted({t["category"] for t in tasks}),
        "files_touched": files_touched,
        "total_tests": sum(t["n_tests"] for t in tasks),
        "tasks": tasks,
    }


def render_md(rep: dict, repo_name: str) -> str:
    lines = [
        "# taskforge evidence report", "",
        f"Codebase under test: `{repo_name}`", "",
        f"- Tasks generated: **{rep['total']}**",
        f"- Validated discriminating (tests fail on base, pass on reference solution): "
        f"**{rep['discriminating']}/{rep['total']}**",
        f"- Total generated test functions: **{rep['total_tests']}**",
        f"- Distinct categories: {len(rep['categories'])}",
        f"- Files touched across tasks: {', '.join('`'+f+'`' for f in rep['files_touched'])}",
        "", "| # | Task | Category | Difficulty | Tests | Base run | Solution run |",
        "|---|---|---|---|---|---|---|",
    ]
    for t in rep["tasks"]:
        lines.append(
            f"| {t['id']} | {t['title']} | {t['category']} | {t['difficulty']} "
            f"| {t['n_tests']} | {t['base_summary']} | {t['solution_summary']} |")
    lines += ["", "Each task directory contains `task.json`, `requirements.md`, "
              "`solution.json` (reference implementation), `tests.json` (generated pytest "
              "suite) and `validation.json` (both execution runs).", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="evidence/run1")
    ap.add_argument("--repo-name", default="fixtures/shop")
    args = ap.parse_args()
    rep = build(args.run)
    with open(os.path.join(args.run, "results.json"), "w") as f:
        json.dump(rep, f, indent=2)
    with open(os.path.join(args.run, "report.md"), "w") as f:
        f.write(render_md(rep, args.repo_name))
    print(f"{rep['discriminating']}/{rep['total']} discriminating, "
          f"{rep['total_tests']} tests, {len(rep['categories'])} categories")
