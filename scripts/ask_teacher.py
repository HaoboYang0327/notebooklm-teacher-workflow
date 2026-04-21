#!/usr/bin/env python3
"""Query a fixed NotebookLM teacher and normalize the result for Codex."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Any


DEFAULT_NOTEBOOK = os.environ.get("NLM_TEACHER_NOTEBOOK", "teacher-notebook")
NO_SOLUTION_MARKER = os.environ.get("NLM_NO_SOLUTION_MARKER", "").strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Query a fixed NotebookLM notebook through nlm."
    )
    parser.add_argument("--question", required=True, help="Question to ask the teacher.")
    parser.add_argument(
        "--conversation-id",
        help="Reuse a previous NotebookLM conversation for follow-up questions.",
    )
    parser.add_argument(
        "--notebook",
        default=DEFAULT_NOTEBOOK,
        help=f"Notebook ID or alias to query (default: {DEFAULT_NOTEBOOK}).",
    )
    parser.add_argument("--profile", help="NotebookLM profile to use.")
    parser.add_argument(
        "--source-ids",
        help="Optional comma-separated source IDs for a narrower query.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=120.0,
        help="NotebookLM query timeout in seconds.",
    )
    parser.add_argument(
        "--include-raw",
        action="store_true",
        help="Include the full raw NotebookLM payload in the output.",
    )
    return parser


def emit(payload: dict[str, Any], exit_code: int = 0) -> int:
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return exit_code


def classify_cli_error(stderr: str, stdout: str) -> str:
    text = f"{stdout}\n{stderr}".lower()
    auth_markers = (
        "authentication",
        "cookies have expired",
        "expired",
        "credential",
        "login",
    )
    if any(marker in text for marker in auth_markers):
        return "auth_error"
    return "cli_error"


def main() -> int:
    args = build_parser().parse_args()

    cmd = [
        "nlm",
        "notebook",
        "query",
        args.notebook,
        args.question,
        "--json",
        "--timeout",
        str(args.timeout),
    ]
    if args.conversation_id:
        cmd.extend(["--conversation-id", args.conversation_id])
    if args.profile:
        cmd.extend(["--profile", args.profile])
    if args.source_ids:
        cmd.extend(["--source-ids", args.source_ids])

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return emit(
            {
                "status": "cli_unavailable",
                "notebook": args.notebook,
                "question": args.question,
                "message": "nlm command not found on PATH.",
            },
            exit_code=1,
        )

    if result.returncode != 0:
        return emit(
            {
                "status": classify_cli_error(result.stderr, result.stdout),
                "notebook": args.notebook,
                "question": args.question,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
                "exit_code": result.returncode,
            },
            exit_code=1,
        )

    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return emit(
            {
                "status": "parse_error",
                "notebook": args.notebook,
                "question": args.question,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
            },
            exit_code=1,
        )

    value = payload.get("value", payload)
    answer = value.get("answer", "")
    citations = value.get("citations") or {}
    references = value.get("references") or []
    inline_citations = re.findall(r"\[\d+(?:[-–]\d+)?\]", answer)
    explicit_no_solution = bool(NO_SOLUTION_MARKER and NO_SOLUTION_MARKER in answer)
    citations_present = bool(citations) and bool(inline_citations)
    status = "ok" if citations_present and not explicit_no_solution else "no_solution"
    compact_references = [
        {
            "citation_number": reference.get("citation_number"),
            "source_id": reference.get("source_id"),
        }
        for reference in references
    ]

    normalized = {
        "status": status,
        "notebook": args.notebook,
        "question": args.question,
        "answer": answer,
        "conversation_id": value.get("conversation_id"),
        "citations_present": citations_present,
        "citation_markers": inline_citations,
        "citations": citations,
        "sources_used": value.get("sources_used") or [],
        "raw_references": compact_references,
    }
    if args.include_raw:
        normalized["raw"] = value
    return emit(normalized)


if __name__ == "__main__":
    raise SystemExit(main())
