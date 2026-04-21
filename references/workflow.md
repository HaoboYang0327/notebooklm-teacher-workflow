# Workflow Reference

## Behavior

- Treat the NotebookLM notebook as a read-only teacher.
- Query the notebook before answering source-backed questions from memory.
- Preserve citation markers from NotebookLM in the final Codex answer.
- Reuse `conversation_id` only for follow-up questions on the same topic.
- Return `status=no_solution` when the answer is not source-backed enough for
  reuse.
- Use the teacher answer to drive local coding, file search, experiments, or
  synthesis.

## Notebook Binding

- Bind the workflow to a specific notebook with `--notebook <alias-or-id>`.
- Or set `NLM_TEACHER_NOTEBOOK=<alias-or-id>` once for repeated use.
- Notebook aliases can be managed with `nlm alias set`.

## Suggested Output Shape

```markdown
## Teacher Says
- source-backed findings with citations

## What I Did
- commands, code, experiments, or local observations

## Conclusion
- final answer tied back to teacher evidence

## Not Covered by the Teacher
- unresolved or weakly supported items
```

## Failure Conditions

- `nlm` is missing from `PATH`
- authentication has expired
- the notebook alias or ID is invalid
- NotebookLM returns non-JSON output
- the notebook answer does not contain usable citations
