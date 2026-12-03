# Innodata Track 1 spec (from the official participant guide)

- Base repo: pallets/click @ 8.5.1, base_commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (2434 tests pass locally).
- 5 substantively distinct FEATURE tasks (no bug fixes, not upstream, each from clean base).
- Harbor 0.25.x task package: instruction.md, task.toml, environment/Dockerfile, solution/solve.sh, tests/test.sh + feature tests.
- Hackathon extras: tests/fail_to_pass.json, tests/pass_to_pass.json (SWE-bench style), base_commit in task.toml, license field.
- Reward: 0 if any regression test fails; 1.0 if all feature tests pass; else fraction of feature tests passing; null on env crash.
- Grading runs: harbor run -p <task> -a nop (expect 0.0) and -a oracle (expect 1.0) in Docker.
- Deliverables: repo, sample packages, validation evidence (mutation testing recommended), tech explanation doc, walkthrough video, deck PDF, dashboard form (brief 1024 chars, stack 1024, repo link, video link, deck <=5MB PDF).
- Verifier contract: tests/test.sh writes reward to /logs/verifier/reward.txt.
- Sandbox has no Docker: local validation replicates the reward logic with plain pytest on temp clones; Dockerfiles ship for the judges' environment.
