#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from interpreter.dsl_parser import DSLParser
from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer


@pytest.fixture(scope="module")
def dsl_ast():
    """Load all DSL scripts once per test module."""
    parser = DSLParser()
    merged_ast = {}
    scripts_dir = ROOT_DIR / "scripts"
    for filepath in scripts_dir.glob("*.dsl"):
        merged_ast.update(parser.parse(filepath.read_text(encoding="utf-8")))
    return merged_ast


@pytest.fixture
def runtime(dsl_ast):
    """Fresh runtime instance for each test."""
    return DSLRuntime(dsl_ast)


@pytest.fixture
def recognizer():
    """LLM intent recognizer with deterministic rule-based behaviour."""
    return LLMIntentRecognizer(api_key="test-key")
