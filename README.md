# notebooklm-teacher-workflow

`notebooklm-teacher-workflow` is a reusable Codex skill that turns a fixed NotebookLM notebook into a read-only research teacher.

Instead of pasting papers directly into Codex context, you keep the papers inside NotebookLM, query the notebook when domain knowledge is needed, preserve citations, and then let Codex continue with coding, experiments, or analysis.

This repository contains the skill itself. It does not bundle or reproduce the upstream `notebooklm-mcp-cli` project. Install that dependency separately and refer to its repository for its own implementation, license, and documentation.

Upstream dependency repository:
- `notebooklm-mcp-cli`: https://github.com/jacob-bd/notebooklm-mcp-cli

## What This Skill Does

- queries a fixed NotebookLM notebook through `nlm notebook query`
- preserves NotebookLM citation markers
- normalizes the answer into machine-friendly JSON
- returns `no_solution` when the notebook cannot support the answer strongly enough
- keeps the notebook read-only and pushes the actual coding or analysis work back to Codex

## Requirements

- `uv`
- `notebooklm-mcp-cli`
- a valid NotebookLM login session

Install the upstream dependency:

```bash
uv tool install notebooklm-mcp-cli
```

## Install the Skill

Clone this repository into your Codex skills directory:

```bash
git clone https://github.com/HaoboYang0327/notebooklm-teacher-workflow.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/notebooklm-teacher-workflow"
```

## Bind the Skill to a Notebook

You can use either a notebook ID or an alias.

Set a NotebookLM alias:

```bash
nlm alias set teacher-notebook "<NOTEBOOK_UUID>" --type notebook
```

Then either:

```bash
export NLM_TEACHER_NOTEBOOK="teacher-notebook"
```

or pass the notebook explicitly on each call:

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --question "What does the notebook say about this method?"
```

## Configure the Notebook Persona

NotebookLM itself can hold a notebook-specific teacher persona:

```bash
nlm chat configure "<NOTEBOOK_UUID>" \
  --goal custom \
  --prompt "$(cat references/prompt-template.md | sed -n '/^```text$/,/^```$/p' | sed '1d;$d')" \
  --response-length longer
```

Adapt the prompt to your domain before applying it.

## Usage

Basic query:

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --question "Summarize the key claims about the method and keep citations."
```

Explicit notebook:

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --question "What are the known failure modes?" \
  --timeout 180
```

Follow-up query on the same conversation:

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --conversation-id "<CONVERSATION_ID>" \
  --question "Compare that result to the baseline."
```

## Repository Layout

- `SKILL.md`: Codex skill instructions
- `agents/openai.yaml`: skill interface metadata
- `scripts/ask_teacher.py`: query wrapper
- `references/workflow.md`: workflow behavior and failure conditions
- `references/prompt-template.md`: reusable NotebookLM persona template
- `README.md`: English overview
- `README.zh-CN.md`: Chinese overview
- `LICENSE`: MIT license
