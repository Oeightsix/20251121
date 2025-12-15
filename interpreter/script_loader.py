"""
Helper utilities for loading DSL scripts from disk.

This module centralizes script loading logic so both CLI and web server can
reuse the same behavior.
"""

import os
from typing import Dict, List

from interpreter.dsl_parser import DSLParser, DSLParseError


def load_scripts(script_dir: str = "scripts") -> Dict[str, List[dict]]:
    """
    Load and merge all ``*.dsl`` scripts from a directory into a single AST map.

    Args:
        script_dir: Directory containing DSL files.

    Returns:
        A dictionary mapping intent name to action list.
    """
    parser = DSLParser()
    merged_ast: Dict[str, List[dict]] = {}

    if not os.path.exists(script_dir):
        raise FileNotFoundError(f"Script directory not found: {script_dir}")

    for filename in sorted(os.listdir(script_dir)):
        if not filename.endswith(".dsl"):
            continue
        filepath = os.path.join(script_dir, filename)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                ast = parser.parse(f.read())
                merged_ast.update(ast)
        except DSLParseError as exc:
            raise DSLParseError(f"{filepath}: {exc}") from exc
        except Exception as exc:  # pragma: no cover - defensive
            raise RuntimeError(f"Failed to load {filepath}: {exc}") from exc

    return merged_ast


__all__ = ["load_scripts"]
