# Add Regex parameter type for regular expression validation

Introduce a new click.Regex parameter type that validates and matches string inputs against a regular expression pattern, raising a BadParameter error on failure with a customizable error message.

You are working in a checkout of the `click` library at commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (tag 8.5.1). The repo is at /repo and installed editable.

## Requirements
- Implement a Regex class subclassing ParamType in src/click/types.py.
- Accept a string pattern or pre-compiled re.Pattern object in the constructor.
- Optionally accept a custom error message or format the default message with the pattern.
- Export Regex in click/__init__.py and make it available in click namespace.
- Add unit tests covering successful matches, failed matches, custom error messages, and pre-compiled patterns.

## Acceptance criteria
- Input strings matching the regex pattern are successfully validated and returned.
- Input strings failing to match raise a BadParameter exception.
- Custom error messages can be supplied via the constructor.
- Pre-compiled re.Pattern objects work identically to string patterns.

Implement the feature in the repository so the new tests pass and all existing tests keep passing.
