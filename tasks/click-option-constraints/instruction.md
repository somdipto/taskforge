# Built-in Option Interdependency and Mutual Exclusivity Constraints

Introduce declarative decorators (@click.mutually_exclusive and @click.depends_on) to enforce relationships and constraints between command-line options directly in Click.

You are working in a checkout of the `click` library at commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (tag 8.5.1). The repo is at /repo and installed editable.

## Requirements
- Implement the `@click.mutually_exclusive(*options)` decorator to enforce that at most one option from the specified set can be provided during invocation.
- Implement the `@click.depends_on(option_name, required_option)` decorator (or equivalent constraint mechanism) to ensure that specifying a given option requires another option to also be present.
- Integrate validation checks into Command parameter processing so that constraint violations raise a descriptive UsageError.
- Expose the new decorators cleanly in src/click/decorators.py and include them in the top-level click public namespace.

## Acceptance criteria
- Invoking a command with multiple options marked as mutually exclusive raises a UsageError detailing the conflict.
- Invoking a command with a dependent option while omitting its prerequisite option raises a UsageError specifying the missing requirement.
- Comprehensive unit tests added under tests/ verify successful execution when constraints are satisfied and proper errors when violated.
- Error messages integrate correctly with Click's existing context and formatting utilities.

Implement the feature in the repository so the new tests pass and all existing tests keep passing.
