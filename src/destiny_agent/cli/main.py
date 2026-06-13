from __future__ import annotations

import argparse
import sys

from destiny_agent.baseline.validator import validate_baseline
from destiny_agent.paths import cache_root
from destiny_agent.research.deep_research import deep_research
from destiny_agent.research.normal_research import answer_question
from destiny_agent.util import read_json


def _cmd_ask(args: argparse.Namespace) -> int:
    trace = answer_question(args.question, mode="normal")
    print(trace.final_answer_markdown)
    print(f"\nTrace: {trace.id}")
    return 0


def _cmd_research(args: argparse.Namespace) -> int:
    trace = deep_research(args.question)
    print(trace.final_answer_markdown)
    print(f"\nTrace: {trace.id}")
    return 0


def _cmd_validate_baseline(_: argparse.Namespace) -> int:
    result = validate_baseline()
    for warning in result.warnings:
        print(f"WARNING: {warning}")
    for error in result.errors:
        print(f"ERROR: {error}")
    print("OK" if result.ok else "FAILED")
    return 0 if result.ok else 1


def _cmd_show_trace(args: argparse.Namespace) -> int:
    path = cache_root() / "traces" / f"{args.trace_id}.json"
    data = read_json(path)
    print(f"Question: {data['user_question']}")
    print(f"Mode: {data['mode']}")
    print(f"Baseline files: {len(data['baseline_files_loaded'])}")
    print(f"Search queries: {len(data['search_queries'])}")
    print(f"Pages opened: {len(data['pages_opened'])}")
    print(f"Evidence snippets: {len(data['evidence_snippets'])}")
    print()
    print(data.get("final_answer_markdown", ""))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="destiny_agent")
    sub = parser.add_subparsers(dest="command", required=True)

    ask = sub.add_parser("ask", help="Run normal grounded retrieval.")
    ask.add_argument("question")
    ask.set_defaults(func=_cmd_ask)

    research = sub.add_parser("research", help="Run deeper grounded retrieval.")
    research.add_argument("question")
    research.set_defaults(func=_cmd_research)

    validate = sub.add_parser("validate-baseline", help="Validate baseline claim files.")
    validate.set_defaults(func=_cmd_validate_baseline)

    trace = sub.add_parser("show-trace", help="Show a saved trace summary.")
    trace.add_argument("trace_id")
    trace.set_defaults(func=_cmd_show_trace)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
