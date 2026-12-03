"""Stage runner for the click feature-task pipeline.

One stage per invocation so each LLM call fits a short-lived shell:

  propose  -> task.json (with upstream-collision retry across categories)
  solve    -> solution.json
  tests    -> tests.json
  package  -> Harbor package under tasks/<slug> + filled fail_to_pass.json
  validate -> local nop/oracle-equivalent check, evidence JSON
"""
import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile

from . import click_pipeline as cp

ROOT = os.path.join(os.path.dirname(__file__), "..")
STATE = os.path.join(ROOT, "state")
OUT = os.path.join(ROOT, "tasks")


def _state_dir(slug):
    d = os.path.join(STATE, slug)
    os.makedirs(d, exist_ok=True)
    return d


def _slug(title):
    s = "".join(c.lower() if c.isalnum() else "-" for c in title)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")[:48]


def _dump(d, name, obj):
    with open(os.path.join(d, name), "w") as f:
        json.dump(obj, f, indent=2)


def _load(d, name):
    with open(os.path.join(d, name)) as f:
        return json.load(f)


def cmd_propose(args):
    avoid = []
    if os.path.isdir(STATE):
        for prev in os.listdir(STATE):
            pj = os.path.join(STATE, prev, "task.json")
            if os.path.exists(pj):
                try:
                    avoid.append(_load(STATE and os.path.join(STATE, prev), "task.json")["title"])
                except Exception:
                    pass
    cats = [args.category] if args.category else cp.CATEGORIES
    for attempt in range(6):
        cat = cats[attempt % len(cats)]
        task = cp.propose(cat, avoid)
        ok, found = cp.check_not_upstream(task)
        if ok:
            slug = args.slug or _slug(task["title"])
            d = _state_dir(slug)
            _dump(d, "task.json", task)
            print(json.dumps({"slug": slug, "title": task["title"],
                              "category": task.get("category", cat),
                              "difficulty": task.get("difficulty")}, indent=1))
            return
        print(f"collision with base repo ({found}); retrying", file=sys.stderr)
    sys.exit("could not propose a non-colliding task in 6 tries")


def _public_names(path):
    with open(path, errors="replace") as f:
        tree = ast.parse(f.read())
    out = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out.add(t.id)
    return {n for n in out if not n.startswith("_")}


def _check_solution(changes):
    """Names dropped from the base file, or syntax errors. Returns list of problems."""
    problems = []
    for path, content in changes.items():
        full = os.path.join(cp.CLICK_REPO, path)
        if not os.path.exists(full):
            problems.append(f"file not in base repo: {path}")
            continue
        if len(content) < 200:
            problems.append(f"suspiciously short content for {path}")
            continue
        try:
            ast.parse(content)
        except SyntaxError as e:
            problems.append(f"syntax error in {path}: {e}")
            continue
        base_names = _public_names(full)
        try:
            new_names = _public_names_from_src(content)
        except SyntaxError as e:
            problems.append(f"syntax error in {path}: {e}")
            continue
        dropped = base_names - new_names - {"__all__"}
        if dropped:
            problems.append(f"{path} drops existing top-level names: {sorted(dropped)}")
    return problems


def _public_names_from_src(src):
    tree = ast.parse(src)
    out = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out.add(t.id)
    return {n for n in out if not n.startswith("_")}


def cmd_solve(args):
    d = _state_dir(args.slug)
    task = _load(d, "task.json")
    feedback = None
    for attempt in range(3):
        try:
            sol = cp.solve(task, feedback=feedback)
        except ValueError as e:
            feedback = (f"Edit application failed: {e}. Anchors must be exact verbatim "
                        "copies from the current file and occur exactly once.")
            print(f"solve attempt {attempt+1} anchor failure: {e}", file=sys.stderr)
            continue
        problems = _check_solution(sol["changes"])
        if not problems:
            _dump(d, "solution.json", sol)
            print(json.dumps({"changed": list(sol["changes"]),
                              "notes": sol.get("notes", "")[:300]}, indent=1))
            return
        feedback = ("Your previous answer was rejected for these reasons: "
                    + "; ".join(problems)
                    + ". Return the COMPLETE file content keeping every existing "
                      "top-level function, class and constant intact.")
        print(f"solve attempt {attempt+1} rejected: {problems}", file=sys.stderr)
    sys.exit("solve failed validation 3 times")


def cmd_tests(args):
    d = _state_dir(args.slug)
    task = _load(d, "task.json")
    sol = _load(d, "solution.json")
    tests = cp.write_tests(task, sol["changes"])
    _dump(d, "tests.json", tests)
    print(json.dumps({"checks": tests.get("checks", [])}, indent=1))


def _fresh_clone(dest):
    subprocess.run(["git", "clone", "-q", cp.CLICK_REPO, dest], check=True)
    subprocess.run(["git", "checkout", "-q", cp.BASE_COMMIT], cwd=dest, check=True)


def _install(repo):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", ".", "pytest"],
                   cwd=repo, check=True, capture_output=True)


def _collect_ids(repo, test_path):
    r = subprocess.run([sys.executable, "-m", "pytest", test_path, "--collect-only", "-q",
                        "-p", "no:cacheprovider"], cwd=repo, capture_output=True, text=True)
    return [l.strip() for l in r.stdout.splitlines()
            if l.strip().startswith("tests/") and "::" in l]


def _run(repo, ids, timeout=900):
    if not ids:
        return 1, "no ids"
    r = subprocess.run([sys.executable, "-m", "pytest", *ids, "-q", "--tb=short",
                        "-p", "no:cacheprovider"], cwd=repo, capture_output=True,
                       text=True, timeout=timeout)
    return r.returncode, (r.stdout[-2500:] + "\n" + r.stderr[-800:])


def cmd_package(args):
    d = _state_dir(args.slug)
    task = _load(d, "task.json")
    sol = _load(d, "solution.json")
    tests = _load(d, "tests.json")
    tdir = cp.build_package(task, sol["changes"], tests, args.slug, OUT)

    # Fill fail_to_pass.json with the real node ids collected on a patched clone.
    with tempfile.TemporaryDirectory() as tmp:
        repo = os.path.join(tmp, "repo")
        _fresh_clone(repo)
        patch = os.path.join(tdir, "solution", "patch.diff")
        subprocess.run(["git", "apply", patch], cwd=repo, check=True)
        _install(repo)
        gen = os.path.join(repo, "tests", "test_feature_generated.py")
        shutil.copy(os.path.join(tdir, "tests", "test_feature.py"), gen)
        ids = _collect_ids(repo, "tests/test_feature_generated.py")
        if not ids:
            sys.exit("collected 0 feature test ids - tests broken")
        with open(os.path.join(tdir, "tests", "fail_to_pass.json"), "w") as f:
            json.dump(ids, f, indent=1)
    print(json.dumps({"package": tdir, "feature_tests": len(ids)}, indent=1))


def cmd_validate(args):
    """Local nop/oracle-equivalent: nop on base must score 0, oracle must score 1."""
    tdir = os.path.join(OUT, args.slug)
    ftp = _load(os.path.join(tdir, "tests"), "fail_to_pass.json")
    ptp = _load(os.path.join(tdir, "tests"), "pass_to_pass.json")
    ev = {"slug": args.slug, "feature_tests": len(ftp), "regression_tests": len(ptp)}
    with tempfile.TemporaryDirectory() as tmp:
        # ORACLE: patched clone -> all feature tests pass, regressions pass
        repo = os.path.join(tmp, "oracle")
        _fresh_clone(repo)
        subprocess.run(["git", "apply", os.path.join(tdir, "solution", "patch.diff")],
                       cwd=repo, check=True)
        _install(repo)
        shutil.copy(os.path.join(tdir, "tests", "test_feature.py"),
                    os.path.join(repo, "tests", "test_feature_generated.py"))
        rc_f, out_f = _run(repo, ftp)
        ev["oracle_feature_rc"] = rc_f
        rc_r, out_r = _run(repo, ptp[:200])
        ev["oracle_regression_rc"] = rc_r
        # NOP: clean base -> feature tests must fail
        base = os.path.join(tmp, "base")
        _fresh_clone(base)
        _install(base)
        shutil.copy(os.path.join(tdir, "tests", "test_feature.py"),
                    os.path.join(base, "tests", "test_feature_generated.py"))
        rc_n, out_n = _run(base, ftp)
        ev["nop_feature_rc"] = rc_n
        ev["nop_tail"] = out_n[-600:]
        if rc_f != 0:
            ev["oracle_feature_tail"] = out_f[-1200:]
        if rc_r != 0:
            ev["oracle_regression_tail"] = out_r[-1200:]
    ev["nop_scores_zero"] = ev["nop_feature_rc"] != 0
    ev["oracle_scores_one"] = (ev["oracle_feature_rc"] == 0
                               and ev["oracle_regression_rc"] == 0)
    ev["valid"] = ev["nop_scores_zero"] and ev["oracle_scores_one"]
    os.makedirs(os.path.join(ROOT, "evidence"), exist_ok=True)
    _dump(os.path.join(ROOT, "evidence"), f"validate-{args.slug}.json", ev)
    print(json.dumps(ev, indent=1))
    sys.exit(0 if ev["valid"] else 1)


def main():
    ap = argparse.ArgumentParser(prog="click-stage")
    ap.add_argument("stage", choices=["propose", "solve", "tests", "package", "validate"])
    ap.add_argument("--slug", default=None)
    ap.add_argument("--category", default=None)
    args = ap.parse_args()
    fn = {"propose": cmd_propose, "solve": cmd_solve, "tests": cmd_tests,
          "package": cmd_package, "validate": cmd_validate}[args.stage]
    if args.stage != "propose" and not args.slug:
        ap.error("--slug required")
    fn(args)


if __name__ == "__main__":
    main()
