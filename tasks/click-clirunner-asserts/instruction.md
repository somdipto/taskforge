# Add Result assertion helper methods for CliRunner

Introduce convenience assertion methods (assert_success, assert_failure, assert_output, assert_in_output) on the CliRunner Result class to make CLI test assertions more expressive and concise.

You are working in a checkout of the `click` library at commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (tag 8.5.1). The repo is at /repo and installed editable.

## Requirements
- Add an `assert_success()` method to the `Result` class in `src/click/testing.py` that verifies `exit_code == 0` and includes output in failure messages.
- Add an `assert_failure(exit_code=None)` method to `Result` that verifies a non-zero exit code or a specific matching exit code.
- Add `assert_output(text)` and `assert_in_output(text)` methods to `Result` for validating command output contents.
- Add comprehensive unit tests in `tests/test_testing.py` verifying all new assertion methods under both passing and failing conditions.

## Acceptance criteria
- Calling `result.assert_success()` passes when exit_code is 0 and raises `AssertionError` with output context when it is non-zero.
- Calling `result.assert_failure()` passes when exit_code is non-zero and fails when 0.
- Calling `result.assert_in_output('expected')` correctly checks output content.
- All existing tests pass without regressions.

Implement the feature in the repository so the new tests pass and all existing tests keep passing.
