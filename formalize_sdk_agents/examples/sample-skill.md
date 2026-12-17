---
name: validate-and-summarize-doc
description: Read a document path, validate extracted text, and return a short summary. Use when the user attaches a file path and asks for a validated summary.
disable-model-invocation: true
---

# Validate and summarize document

## Instructions

1. Read the document at the user-provided path.
2. Extract plain text.
3. Run validation: text must be non-empty and at least 50 characters.
4. If validation fails, ask the user once for an alternate path; if still invalid, stop with failure.
5. Summarize the validated text in at most three sentences.

## Workflow checklist

```
Task progress:
- [ ] Document read
- [ ] Text extracted
- [ ] Validation passed
- [ ] Summary produced
```

## Scripts

```bash
python scripts/extract_text.py <path>
```

Exit code 0 means success; stderr contains errors on failure.

## Output format

Return markdown:

```markdown
## Summary
...
## Validation
passed: true|false
```