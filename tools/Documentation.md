# Documentation draft generator

From the repository root, run:

```powershell
python .\tools\Documentation.py "Create Documentation" --output .\project-documentation-draft.md
```

`Create Documentation` can also be supplied as two separate arguments. The
command requires a new output path and refuses to overwrite an existing file.
It reads `backlog.md` and `project_spec.md` from the repository root by default;
use `--backlog PATH` and `--spec PATH` to select other UTF-8 Markdown sources.
Source files must have the expected documentation checklist and specification
section headings. Errors are reported with a nonzero exit code.

The resulting Markdown contains a topic-by-topic verification checklist, the
documentation backlog, and selected specification sections. It is a **draft**,
not a description of verified functionality: the specification contains planned
features and unresolved choices. Review and complete all sections against the
actual implementation and confirmed configuration before using or publishing it.

The selected source sections are copied into the output without secret
redaction. Do not put credentials in the sources; review the output for sensitive
information and production credentials before sharing. The generator does not
read environment variables, connect to external services, create a `.env`
template, or verify implementation and configuration.