# Module 12 Completion Report

## Instruction File
- Filename: instructions/use-Documentation.agent.md

````markdown
# Use the documentation draft generator

- Use [Documentation.py](../tools/Documentation.py) when asked to generate a documentation draft for the Meeting Notes Action Item Processor from its backlog and specification. Do not run it merely to create or edit an instruction file.
- Obtain an output path for the new Markdown draft. The tool refuses to overwrite an existing file; choose a different path rather than deleting or replacing existing content.
- From the repository root, run the command with the configured Python interpreter:

  ```powershell
  python .\tools\Documentation.py "Create Documentation" --output .\project-documentation-draft.md
  ```

- The quoted command may also be passed as two arguments, `Create Documentation`. By default, the tool reads [backlog.md](../backlog.md) and [project_spec.md](../project_spec.md). Use `--backlog PATH` and `--spec PATH` for alternative UTF-8 Markdown sources; they must contain the headings and documentation checklist expected by the tool. See the [usage guide](../tools/Documentation.md).
- Treat the result as an **unverified draft**, not evidence that planned features, configuration, or decisions are implemented or confirmed. Review its checklist and specification material against current code and confirmed configuration; clearly identify missing or unresolved details before use or publication.
- The tool copies selected source content without redacting secrets and does not verify the implementation, create a configuration template, or connect to external services. Do not supply sources containing credentials; review the output for sensitive information and production credentials before sharing.
- Check the exit status and report the output path only after successful creation. Surface source, parsing, and file errors explicitly; do not claim a draft was created after a failure.
````

## Script File
- Filename: tools/Documentation.py
- Language: Python

```python
"""Generate a reviewable project-documentation draft from backlog and specification."""

import argparse
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SPEC_HEADINGS = (
    "## 2. Goals",
    "## 3. Non-Goals (v1)",
    "## 4. User Workflow",
    "## 5. Functional Requirements",
    "## 6. Non-Functional Requirements",
    "## 9. Open Questions / Assumptions to Confirm",
    "## 10. Future Enhancements (out of scope for v1)",
    "## 11. Summary of Key Decisions (from requirements interview)",
)
TOPICS = (
    ("Installation and startup", "Confirm supported Python versions, dependencies, installation, and the actual local start command."),
    ("Configuration and credentials", "List required environment variable names, safe setup, and the configuration template; never include secret values."),
    ("Teams transcripts and meeting metadata", "Confirm supported export formats, export instructions, metadata inputs, and malformed or empty transcript handling."),
    ("Jira projects and priorities", "Document confirmed project/board mappings and permitted Jira priority values."),
    ("Duplicate review", "Confirm search scope, similarity strategy, match presentation, and available user decisions."),
    ("Local persistence", "Document database location, stored data, retention, access protection, and backup and restore."),
    ("Claude and Jira integration", "Document credentials, permissions, rate limits, setup, and troubleshooting for the implemented integrations."),
    ("Workflow and recovery", "Document the implemented end-to-end workflow, zero-item results, partial failures, retries, and uncertain outcomes."),
    ("Limitations and future enhancements", "Separate current limitations from planned work and future enhancements."),
    ("Review before publishing", "Verify every statement against implementation and configuration, and remove secrets and production credentials."),
)


def section(text: str, heading: str) -> str:
    lines = text.splitlines()
    matches = [index for index, line in enumerate(lines) if line.strip() == heading]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one section heading: {heading}")
    start = matches[0] + 1
    end = next(
        (index for index in range(start, len(lines)) if re.match(r"^##\s+", lines[index])),
        len(lines),
    )
    body = "\n".join(lines[start:end]).strip()
    if not body:
        raise ValueError(f"section is empty: {heading}")
    return body


def generate(backlog: str, specification: str) -> str:
    documentation = section(backlog, "## Documentation")
    checklist = [line for line in documentation.splitlines() if re.match(r"^\s*-\s+\[[ xX]\]\s+\S", line)]
    if not checklist:
        raise ValueError("the backlog Documentation section contains no checklist items")
    spec_sections = [(heading, section(specification, heading)) for heading in SPEC_HEADINGS]
    output = [
        "# Meeting Notes Action Item Processor — Documentation Draft",
        "",
        "> **Draft, not verified operational documentation.** The backlog and",
        "> specification describe requirements and plans, not proof of implementation.",
        "> Verify all details against the current code and configuration before use.",
        "> Review for secrets and production credentials before sharing or publishing.",
        "",
        "## Documentation topics requiring verification",
        "",
    ]
    for title, guidance in TOPICS:
        output.extend((f"### {title}", "", f"**Unverified / to complete:** {guidance}", ""))
    output.extend((
        "## Documentation backlog",
        "",
        "Source checklist, copied for review. A checked item is not independent proof",
        "that the corresponding documentation or behavior is current.",
        "",
        *checklist,
        "",
        "## Specification reference material",
        "",
        "The following is copied from the project specification. It describes intended",
        "behavior, decisions, or open questions; it must not be treated as verified",
        "current functionality. Reconcile it with the implementation before publishing.",
        "",
    ))
    for heading, body in spec_sections:
        output.extend((f"### {heading.removeprefix('## ')}", "", body, ""))
    return "\n".join(output)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="+", help='use "Create Documentation"')
    parser.add_argument("--output", required=True, type=Path, help="path for the new Markdown draft")
    parser.add_argument("--backlog", type=Path, default=ROOT / "backlog.md", help="source backlog Markdown")
    parser.add_argument("--spec", type=Path, default=ROOT / "project_spec.md", help="source specification Markdown")
    args = parser.parse_args(argv)
    if args.command not in (["Create", "Documentation"], ["Create Documentation"]):
        parser.error('command must be "Create Documentation"')
    try:
        backlog = args.backlog.read_text(encoding="utf-8")
        specification = args.spec.read_text(encoding="utf-8")
        draft = generate(backlog, specification)
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            output.write(draft)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error creating documentation: {error}", file=sys.stderr)
        return 1
    print(f"Documentation draft created: {args.output}")
    print("Review implementation, configuration, and sensitive content before publishing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Script Execution Output
```text
usage: Documentation.py [-h] --output OUTPUT [--backlog BACKLOG] [--spec SPEC]
                        command [command ...]

Generate a reviewable project-documentation draft from backlog and
specification.

positional arguments:
  command            use "Create Documentation"

options:
  -h, --help         show this help message and exit
  --output OUTPUT    path for the new Markdown draft
  --backlog BACKLOG  source backlog Markdown
  --spec SPEC        source specification Markdown
```
