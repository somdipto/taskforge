import argparse
import json
import os

from .generate import CATEGORIES, generate_one


def main():
    ap = argparse.ArgumentParser(prog="taskforge")
    ap.add_argument("--repo", required=True, help="path to the codebase to generate tasks from")
    ap.add_argument("--n", type=int, default=5, help="number of tasks to generate")
    ap.add_argument("--out", default="evidence/run", help="output directory")
    ap.add_argument("--start", type=int, default=0, help="category rotation offset")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    results, avoid = [], []
    for i in range(args.n):
        cat = CATEGORIES[(args.start + i) % len(CATEGORIES)]
        print(f"[{i+1}/{args.n}] category: {cat}", flush=True)
        try:
            r = generate_one(args.repo, cat, args.out, avoid)
        except Exception as e:  # noqa: BLE001
            print(f"  FAILED: {e}", flush=True)
            results.append({"category": cat, "error": str(e)[:300]})
            continue
        avoid.append(r["task"]["title"])
        results.append(r)
        print(f"  {r['id']}: discriminating={r['discriminating']} "
              f"(base: {r['base_summary']} | sol: {r['solution_summary']})", flush=True)
    with open(os.path.join(args.out, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    ok = sum(1 for r in results if r.get("discriminating"))
    print(f"done: {ok}/{len(results)} discriminating tasks in {args.out}")


if __name__ == "__main__":
    main()
