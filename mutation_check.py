#!/usr/bin/env python3
"""Mutation evidence: for each task, apply the patch minus its last hunk
(a weaker, incomplete implementation) and show the feature tests catch it,
producing a fractional (non-1.0) reward."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
CLICK = os.path.join(ROOT, "base-repos", "click")
BASE = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"


def split_hunks(patch):
    """Split a unified diff into (header, [file blocks])."""
    lines = patch.splitlines(True)
    blocks, cur = [], []
    for l in lines:
        if l.startswith("diff --git") and cur:
            blocks.append("".join(cur))
            cur = []
        cur.append(l)
    if cur:
        blocks.append("".join(cur))
    return blocks


def drop_last_hunk(patch):
    """Remove the last @@ hunk of the last file block, keep git-apply validity."""
    blocks = split_hunks(patch)
    last = blocks[-1]
    hunk_starts = [m.start() for m in re.finditer(r"(?m)^@@ ", last)]
    if len(hunk_starts) < 2 and len(blocks) > 1:
        # single hunk in last block: drop whole file block instead
        return "".join(blocks[:-1]), "dropped-file"
    cut = last[:hunk_starts[-1]]
    # fix the - count in the file header is not needed: git apply only needs
    # internally consistent hunks, and we removed a whole trailing hunk.
    return "".join(blocks[:-1]) + cut, "dropped-hunk"


def run(slug):
    tdir = os.path.join(ROOT, "tasks", slug)
    patch = open(os.path.join(tdir, "solution", "patch.diff")).read()
    ftp = json.load(open(os.path.join(tdir, "tests", "fail_to_pass.json")))
    mutant, mode = drop_last_hunk(patch)
    out = {"slug": slug, "mutation": mode, "feature_tests": len(ftp)}
    with tempfile.TemporaryDirectory() as tmp:
        repo = os.path.join(tmp, "repo")
        subprocess.run(["git", "clone", "-q", CLICK, repo], check=True)
        subprocess.run(["git", "checkout", "-q", BASE], cwd=repo, check=True)
        with open(os.path.join(tmp, "m.diff"), "w") as f:
            f.write(mutant)
        r = subprocess.run(["git", "apply", os.path.join(tmp, "m.diff")],
                           cwd=repo, capture_output=True, text=True)
        if r.returncode != 0:
            out["applied"] = False
            out["note"] = r.stderr[-300:]
            return out
        out["applied"] = True
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", ".", "pytest"],
                       cwd=repo, check=True, capture_output=True)
        shutil.copy(os.path.join(tdir, "tests", "test_feature.py"),
                    os.path.join(repo, "tests", "test_feature_generated.py"))
        passed = 0
        for tid in ftp:
            rr = subprocess.run([sys.executable, "-m", "pytest", tid, "-q", "--tb=no",
                                 "-p", "no:cacheprovider"], cwd=repo,
                                capture_output=True, text=True)
            if rr.returncode == 0:
                passed += 1
        out["mutant_passed"] = passed
        out["reward_if_agent_submitted_mutation"] = passed / len(ftp) if ftp else 0
        out["caught"] = passed < len(ftp)
    return out


if __name__ == "__main__":
    slugs = sys.argv[1:]
    results = [run(s) for s in slugs]
    os.makedirs(os.path.join(ROOT, "evidence"), exist_ok=True)
    with open(os.path.join(ROOT, "evidence", "mutation.json"), "w") as f:
        json.dump(results, f, indent=1)
    print(json.dumps(results, indent=1))
