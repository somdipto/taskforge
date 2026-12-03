"""Run one pipeline stage per invocation (fits short-lived shells)."""
import argparse
import json
import os

from . import llm, repo_tools, validate
from .generate import propose_task, solve_task, write_tests, slugify, CATEGORIES


def _load_task(tdir):
    with open(os.path.join(tdir, "task.json")) as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(prog="taskforge-stage")
    ap.add_argument("stage", choices=["propose", "solve", "tests", "validate"])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--task-dir", required=True)
    ap.add_argument("--category", default=None)
    ap.add_argument("--avoid", default="")
    args = ap.parse_args()

    os.makedirs(args.task_dir, exist_ok=True)
    files = repo_tools.snapshot_files(args.repo)

    if args.stage == "propose":
        avoid = [a for a in args.avoid.split("|") if a]
        task = propose_task(files, args.category or CATEGORIES[0], avoid)
        with open(os.path.join(args.task_dir, "task.json"), "w") as f:
            json.dump(task, f, indent=2)
        with open(os.path.join(args.task_dir, "requirements.md"), "w") as f:
            f.write(f"# {task['title']}\n\n{task['summary']}\n\n## Requirements\n")
            f.writelines(f"- {r}\n" for r in task["requirements"])
            f.write("\n## Acceptance criteria\n")
            f.writelines(f"- {a}\n" for a in task["acceptance_criteria"])
        print("proposed:", task["title"])

    elif args.stage == "solve":
        task = _load_task(args.task_dir)
        solution = solve_task(files, task)
        with open(os.path.join(args.task_dir, "solution.json"), "w") as f:
            json.dump(solution, f, indent=2)
        print("solved:", list(solution["changes"]))

    elif args.stage == "tests":
        task = _load_task(args.task_dir)
        with open(os.path.join(args.task_dir, "solution.json")) as f:
            solution = json.load(f)
        tests = write_tests(files, task, solution["changes"])
        with open(os.path.join(args.task_dir, "tests.json"), "w") as f:
            json.dump(tests, f, indent=2)
        print("tests:", list(tests["test_files"]))

    elif args.stage == "validate":
        with open(os.path.join(args.task_dir, "solution.json")) as f:
            solution = json.load(f)
        with open(os.path.join(args.task_dir, "tests.json")) as f:
            tests = json.load(f)
        base = repo_tools.copy_repo(args.repo)
        repo_tools.apply_changes(base, tests["test_files"])
        base_res = validate.run_pytest(base)
        sol = repo_tools.copy_repo(args.repo)
        repo_tools.apply_changes(sol, solution["changes"])
        repo_tools.apply_changes(sol, tests["test_files"])
        sol_res = validate.run_pytest(sol)
        disc = (not base_res["passed"]) and sol_res["passed"]
        with open(os.path.join(args.task_dir, "validation.json"), "w") as f:
            json.dump({
                "discriminating": disc,
                "base_run": {"passed": base_res["passed"], "summary": base_res["summary"]},
                "solution_run": {"passed": sol_res["passed"], "summary": sol_res["summary"]},
            }, f, indent=2)
        print("discriminating:", disc, "| base:", base_res["summary"], "| sol:", sol_res["summary"])


if __name__ == "__main__":
    main()
