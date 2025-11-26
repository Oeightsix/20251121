#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Quick helper to parse a DSL file and print part/all of its AST.

Usage:
    python tools/show_ast.py scripts/greeting.dsl
    python tools/show_ast.py scripts/faq.dsl --intent FAQ
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from interpreter.dsl_parser import DSLParser  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Inspect parsed AST for a DSL script.")
    parser.add_argument("script", help="Path to .dsl file (relative to repo root)")
    parser.add_argument("--intent", help="Only show AST for a specific intent")
    parser.add_argument("--head", type=int, default=3, help="Only print first N actions (default: 3)")
    args = parser.parse_args()

    script_path = (ROOT / args.script).resolve()
    if not script_path.exists():
        parser.error(f"Script file not found: {script_path}")

    text = script_path.read_text(encoding="utf-8")
    ast = DSLParser().parse(text)

    if args.intent:
        intent = args.intent
        if intent not in ast:
            parser.error(f"Intent '{intent}' not found in {args.script}")
        actions = ast[intent]
        snippet = actions[: args.head]
        print(json.dumps({intent: snippet}, ensure_ascii=False, indent=2))
    else:
        # print all intents but truncate each to first N actions
        preview = {name: actions[: args.head] for name, actions in ast.items()}
        print(json.dumps(preview, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
