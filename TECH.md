# Technical explanation

## What taskforge is

A Coding Task Factory: it produces Harbor 0.25.x task packages for evaluating
LLM coding agents, each built on the real `pallets/click` repository at a pinned
base commit (8.5.1, `cf19179e`). Each package is a feature-development task with
an oracle solution, a discriminating test suite, and SWE-bench-style scoring.

## Why these choices

**Real repo, real commit.** Synthetic fixtures make tasks that are easy to
generate but easy to game and poor at measuring real coding ability. Building on
click means the task exists inside a real codebase with real conventions, a real
test suite (2434 tests at base), and real regression risk, which is exactly what
the pass_to_pass gate measures.

**Features, not bug fixes.** Every task asks for a capability that does not exist
upstream. Before a task is accepted, the pipeline greps the base sources for the
proposed public names and rejects any proposal that collides, so the base is
guaranteed not to contain the feature and a nop agent must score 0.

**Anchored edits, not rewrites.** The solver LLM returns surgical edits
(insert_before / insert_after / replace) pinned to verbatim anchors from the
current file, not full-file rewrites. Rewriting 47 KB modules from a truncated
view silently drops existing code; anchored edits cannot. Every solution then
passes a public-name preservation check (AST diff of top-level functions,
classes, constants against the base file) before it is accepted.

**Tests written against the reference, verified against both sides.** The test
suite is generated to cover every acceptance criterion plus edge cases, with
explicit CliRunner semantics (standalone_mode converts UsageError to exit code
2). Tests are then executed against the clean base (must fail) and the oracle
solution (must pass), so only genuinely discriminating tests ship.

## Pipeline

1. **propose** — the LLM invents a feature in a rotating category (parameter
   types, option constraints, help formatting, testing helpers, prompting),
   given the repo tree and key sources. Collision check against the base.
2. **solve** — the LLM implements it as anchored edits; name-preservation gate;
   up to 3 attempts with machine feedback.
3. **tests** — the LLM writes the pytest suite with CliRunner-correct semantics.
4. **package** — Harbor layout: instruction.md, task.toml (repository +
   base_commit + license), Dockerfile, solve.sh + patch.diff, test.sh,
   fail_to_pass.json / pass_to_pass.json with real collected node ids
   (600 regression ids per task drawn from the base suite modules the change
   touches plus core).
5. **validate** — nop/oracle-equivalent harness (no Docker needed): fresh clone
   at base, nop must score 0.0, oracle must score 1.0 with the full regression
   subset green.
6. **mutation** — the oracle patch minus its last hunk (a weaker, incomplete
   implementation) must be caught by the feature tests; all five mutations
   scored 0.0.

## Reward semantics (tests/test.sh)

- any pass_to_pass failure -> 0.0
- all fail_to_pass pass -> 1.0
- otherwise -> fraction of feature tests passing
- reward written to /logs/verifier/reward.txt

## Known limits

- Regression ids are capped at 600 for runtime; the cap is a property of the
  package, not of the base suite.
- Local validation replicates Harbor's reward with plain pytest; the shipped
  Dockerfiles run the same logic in the judges' Harbor environment.
