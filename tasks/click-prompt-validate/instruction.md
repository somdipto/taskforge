# Add multi-choice interactive prompt function

Introduce a new `prompt_multi_choice` utility function in `click.termui` that allows users to interactively select multiple options from a numbered list via CLI prompts.

You are working in a checkout of the `click` library at commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (tag 8.5.1). The repo is at /repo and installed editable.

## Requirements
- Implement `prompt_multi_choice` in `src/click/termui.py` supporting parameters for text, choices, default values, and error streams.
- Display a numbered list of available choices clearly to the user.
- Parse comma- or space-separated numeric indices entered by the user into the corresponding selected choices.
- Validate user input and re-prompt on invalid indices or out-of-range values.
- Respect default selections when user input is empty.

## Acceptance criteria
- Calling `prompt_multi_choice` with a list of choices correctly prints the numbered menu.
- Entering valid indices (e.g., '1,3') returns the expected subset of choices.
- Entering invalid input prompts the user again with a helpful validation message.
- Unit tests covering multi-choice prompting, defaults, and error handling pass successfully in `tests/test_termui.py`.

Implement the feature in the repository so the new tests pass and all existing tests keep passing.
