# notebooklm-teacher-workflow

`notebooklm-teacher-workflow` 是一个可复用的 Codex skill，用来把一个固定的 NotebookLM notebook 变成只读的研究老师。

它的核心思路不是把论文全文直接塞进 Codex 上下文，而是把论文保存在 NotebookLM 里；当任务需要领域知识时，先查询 notebook，保留引用，再由 Codex 继续完成代码、实验或分析工作。

这个仓库只包含 skill 本身，不打包也不复述上游 `notebooklm-mcp-cli` 项目的实现与文档。请单独安装该依赖；它自身的实现、许可证和文档以其上游仓库为准。

上游依赖仓库：
- `notebooklm-mcp-cli`：https://github.com/jacob-bd/notebooklm-mcp-cli

## 这个 Skill 做什么

- 通过 `nlm notebook query` 查询一个固定的 NotebookLM notebook
- 保留 NotebookLM 返回的引用标记
- 把答案规整成机器友好的 JSON 结构
- 当 notebook 不能充分支撑回答时返回 `no_solution`
- 保持 notebook 为只读，把真正的编码、实验和分析工作交还给 Codex

## 依赖要求

- `uv`
- `notebooklm-mcp-cli`
- 有效的 NotebookLM 登录会话

安装上游依赖：

```bash
uv tool install notebooklm-mcp-cli
```

## 安装 Skill

把这个仓库克隆到 Codex 的 skills 目录：

```bash
git clone https://github.com/HaoboYang0327/notebooklm-teacher-workflow.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/notebooklm-teacher-workflow"
```

## 绑定到具体 Notebook

你可以使用 notebook UUID，也可以使用 alias。

先设置一个 NotebookLM alias：

```bash
nlm alias set teacher-notebook "<NOTEBOOK_UUID>" --type notebook
```

然后二选一：

```bash
export NLM_TEACHER_NOTEBOOK="teacher-notebook"
```

或者在每次调用时显式指定 notebook：

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --question "What does the notebook say about this method?"
```

## 配置 Notebook Persona

NotebookLM 自身可以为单个 notebook 持久化一个“老师人格”：

```bash
nlm chat configure "<NOTEBOOK_UUID>" \
  --goal custom \
  --prompt "$(cat references/prompt-template.md | sed -n '/^```text$/,/^```$/p' | sed '1d;$d')" \
  --response-length longer
```

在真正应用前，请先按你的研究领域修改这份 prompt 模板。

## 使用方式

基础查询：

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --question "Summarize the key claims about the method and keep citations."
```

显式指定 notebook：

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --question "What are the known failure modes?" \
  --timeout 180
```

在同一轮对话里继续追问：

```bash
uv run ~/.codex/skills/notebooklm-teacher-workflow/scripts/ask_teacher.py \
  --notebook "teacher-notebook" \
  --conversation-id "<CONVERSATION_ID>" \
  --question "Compare that result to the baseline."
```

## 仓库结构

- `SKILL.md`：Codex skill 指令
- `agents/openai.yaml`：skill 接口元数据
- `scripts/ask_teacher.py`：查询包装脚本
- `references/workflow.md`：流程行为与失败条件
- `references/prompt-template.md`：可复用的 NotebookLM persona 模板
- `README.md`：英文说明
- `README.zh-CN.md`：中文说明
- `LICENSE`：MIT 许可证
