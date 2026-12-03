# taskforge

Coding Task Factory — Innodata AI Hackathon, Track 1.

Generates Harbor 0.25.x task packages for LLM coding-agent evaluation: realistic,
self-contained FEATURE tasks built on a real open-source repository, each with an
oracle solution, discriminating tests, and SWE-bench-style fail_to_pass /
pass_to_pass scoring.

## Base repository

[pallets/click](https://github.com/pallets/click) @ 8.5.1
(base commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, BSD-3-Clause, full test
suite green at base: 2434 tests).

## The five tasks (`tasks/`)

| Task | Category | Difficulty | Feature tests | Regression ids |
| --- | --- | --- | --- | --- |
| click-regex-param-type | new parameter type | easy | 6 | 600 |
| click-option-constraints | option interdependencies | medium | 7 | 600 |
| click-help-sections | help output formatting | medium | 5 | 600 |
| click-clirunner-asserts | testing helpers | easy | 7 | 600 |
| click-prompt-validate | prompting / interaction | medium | 5 | 600 |

Each task starts from the clean base commit and asks for a feature that does not
exist upstream (checked by name against the base sources before generation).

## Package layout (per task)

```
tasks/<slug>/
  instruction.md          task statement for the agent
  task.toml               metadata incl. repository, base_commit, license
  environment/Dockerfile  python:3.12-slim, clones click at base_commit, pip -e .
  solution/solve.sh       oracle: applies solution/patch.diff to /repo
  solution/patch.diff     unified diff vs base_commit
  tests/test.sh           verifier: writes reward to /logs/verifier/reward.txt
  tests/test_feature.py   generated feature tests
  tests/fail_to_pass.json feature test ids (SWE-bench style)
  tests/pass_to_pass.json regression test ids from the base suite
```

## Reward semantics

`tests/test.sh` implements:

- any `pass_to_pass` failure -> reward 0.0 (the solution broke existing behavior)
- all `fail_to_pass` pass -> reward 1.0
- otherwise -> fraction of feature tests passing
- environment crash -> no reward file (null)

## Validation

Every task was validated locally with a nop/oracle-equivalent harness
(`taskforge/click_stage.py validate`) that replicates the reward logic without
Docker: fresh clone at base_commit, `pip install -e .`, then

- **nop**: run feature tests on the clean base -> all fail (reward would be 0.0)
- **oracle**: apply `solution/patch.diff`, run feature tests (all pass) and the
  first 200 regression ids (all pass) -> reward would be 1.0

Results: `evidence/validate-*.json` — all five tasks `valid: true`.

On the judges' machines the same check runs in Docker with Harbor:

```
harbor run -p tasks/<slug> -a nop     # expect 0.0
harbor run -p tasks/<slug> -a oracle  # expect 1.0
```

## Pipeline (`taskforge/`)

- `click_pipeline.py` — propose (LLM invents a feature, name-checked against the
  base so it cannot already exist), solve (LLM produces anchored surgical edits:
  insert_before / insert_after / replace on verbatim anchors, materialized into
  full files), write_tests (discriminating pytest suite), package builder.
- `click_stage.py` — stage runner (propose / solve / tests / package / validate)
  with quality gates: public-name preservation check on every solution, anchor
  uniqueness, and the nop/oracle validation gate above.
- `llm.py` — Gemini client (stdlib only).

`prototype/` holds the earlier synthetic-fixture prototype kept for reference;
the shipped tasks are all built on the real click repository per the brief.

## License

Task packages are derived from pallets/click (BSD-3-Clause). Pipeline code: MIT.
