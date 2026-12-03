# Native Option Sections in Help Output

Add support for organizing command options into named sections in help output via a new 'section' parameter on options and decorators.

You are working in a checkout of the `click` library at commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 (tag 8.5.1). The repo is at /repo and installed editable.

## Requirements
- Add a 'section' parameter to the Option class and the @click.option decorator.
- Update Command.format_options to group parameters by their section attribute and render them under distinct section headings.
- Ensure options without a section continue to render under the default 'Options:' heading.

## Acceptance criteria
- Help output correctly displays custom option sections with appropriate headings.
- Order of options within sections and order of sections are preserved correctly.
- Comprehensive pytest unit tests cover grouped and ungrouped option help formatting.

Implement the feature in the repository so the new tests pass and all existing tests keep passing.
