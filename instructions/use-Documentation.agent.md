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
