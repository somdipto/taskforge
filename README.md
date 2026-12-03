# taskforge — Coding Task Factory

A reusable pipeline that turns an existing codebase into realistic, validated
software-development tasks, complete with requirements, a working reference
solution, and automated tests.

Built for the Innodata AI Hackathon — Challenge 01: Coding Task Factory.

## What it does

Given any Python repository, taskforge:

1. **Analyses** the codebase (file tree + module sources).
2. **Proposes** a realistic feature task: title, summary, requirements,
   acceptance criteria, target files, difficulty — the kind of ticket a product
   manager would actually write.
3. **Implements** a reference solution: complete new contents for every file
   the feature touches.
4. **Writes** a pytest suite covering every acceptance criterion plus edge
   cases.
5. **Validates** by execution, not vibes: the generated tests are run against
   the untouched codebase (must FAIL) and against codebase + reference
   solution (must PASS). Only tasks whose tests discriminate count.

The output of each run is a directory of self-contained task packages:
`task.json`, `requirements.md`, `solution.json`, `tests.json`,
`validation.json`.

## Why this matters

LLM coding benchmarks are only as good as their tasks. Hand-written tasks do
not scale; scraped tasks leak into training data. A task factory that
*executes* its own quality gate produces fresh, private, verifiable tasks on
demand — for benchmarking, fine-tuning data, or interview pipelines.

## Quickstart

```bash
pip install pytest
export GEMINI_API_KEY=...          # any Gemini API key
python -m taskforge.stage_cli propose --repo fixtures/shop --task-dir out/task-01 --category "discount and coupon pricing rules"
python -m taskforge.stage_cli solve    --repo fixtures/shop --task-dir out/task-01
python -m taskforge.stage_cli tests    --repo fixtures/shop --task-dir out/task-01
python -m taskforge.stage_cli validate --repo fixtures/shop --task-dir out/task-01
```

Or run a whole batch (propose → solve → tests → validate per task):

```bash
./run_task.sh 0    # one task against fixtures/shop
./run_task2.sh 0   # one task against fixtures/ledger
```

Aggregate the evidence:

```bash
python -m taskforge.report --run evidence/run1 --repo-name fixtures/shop
```

## Evidence

Two fixture codebases ship with the repo (a shop core and a banking ledger) so
anyone can reproduce the numbers.

| Run | Codebase | Tasks | Discriminating | Generated tests |
|-----|----------|-------|----------------|-----------------|
| run1 | fixtures/shop | 10 | 10/10 | 64 |
| run2 | fixtures/ledger | 4 | 4/4 | 25 |

Full tables with per-task base/solution runs: [run1 report](evidence/run1/report.md),
[run2 report](evidence/run2/report.md).

### Reliability and repeatability

- Validation is deterministic and local: pytest subprocess runs on temp copies
  of the repo. Same inputs, same verdict.
- First-pass generation succeeds most of the time; tasks whose reference
  solution fails its own tests are detected by the validator and regenerated.
  Across the evidence runs, 12 first-pass generations produced 10 valid tasks
  (83%), and every regenerated task passed.
- Diversity comes from a rotating category seed plus an avoid-list of
  previously generated titles: 14 tasks covered 14 distinct features across
  pricing, inventory, orders, catalog, tax, shipping, refunds, loyalty,
  bundles, overdrafts, statements, recurring transfers and fees.

## Design notes

- **Model-agnostic core.** The LLM is one small module (`taskforge/llm.py`,
  ~60 lines, stdlib-only). The evidence here uses Gemini flash-class models;
  any chat-completion API can be dropped in.
- **Staged execution.** Each pipeline stage is a separate CLI call writing
  artifacts to disk, so runs are resumable, inspectable, and cheap to retry.
- **Trust nothing, execute everything.** The pipeline never trusts the model's
  claim that a task works. The validator's base/solution test runs are the
  only source of truth.

## Limitations

- Python repos only (validation shells out to pytest).
- Tasks are scoped to standard-library changes by prompt convention.
- Very large repos need smarter source selection than "include everything
  under 20 KB per file".
