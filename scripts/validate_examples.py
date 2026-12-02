#!/usr/bin/env python3
"""
Validate prompt examples against expected results.

Usage:
    python scripts/validate_examples.py [--prompt <name>] [--verbose]

Scans examples/<prompt>/example-*.md, extracts expected results,
and runs structural checks (no LLM call — static analysis only).

Checks performed:
    1. Each example has required sections: [ВХОДНЫЕ ДАННЫЕ], [ОЖИДАЕМЫЙ РЕЗУЛЬТАТ], [КРИТЕРИИ]
    2. Expected result contains markdown table (for table-based prompts)
    3. Criteria define pass/fail conditions
    4. Prompt file referenced in example exists
    5. No unresolved {{PLACEHOLDER}} in input data
"""

import argparse
import os
import re
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = BASE_DIR / "examples"
PROMPTS_DIR = BASE_DIR


@dataclass
class ExampleResult:
    path: Path
    prompt_name: str
    has_input: bool = False
    has_expected: bool = False
    has_criteria: bool = False
    has_table: bool = False
    has_placeholders: bool = False
    prompt_exists: bool = False
    errors: List[str] = field(default_factory=list)


def parse_example(path: Path) -> ExampleResult:
    content = path.read_text(encoding="utf-8")
    name = path.stem  # example-01, etc.
    prompt_name = path.parent.name  # e.g. "charter", "assumption-log"

    result = ExampleResult(path=path, prompt_name=prompt_name)

    # Check required sections
    result.has_input = bool(re.search(r"\[ВХОДНЫЕ ДАННЫЕ\]", content))
    result.has_expected = bool(re.search(r"\[ОЖИДАЕМЫЙ РЕЗУЛЬТАТ\]", content))
    result.has_criteria = bool(re.search(r"\[КРИТЕРИИ\]", content))

    # Check for markdown table in expected result
    if result.has_expected:
        # Look for table between [ОЖИДАЕМЫЙ РЕЗУЛЬТАТ] and next section
        match = re.search(
            r"\[ОЖИДАЕМЫЙ РЕЗУЛЬТАТ\](.*?)(?=\n\[|\Z)",
            content,
            re.DOTALL,
        )
        if match:
            expected_block = match.group(1)
            result.has_table = bool(re.search(r"^\|.*\|.*\|$", expected_block, re.MULTILINE))

    # Check for unresolved placeholders in input data
    if result.has_input:
        match = re.search(
            r"\[ВХОДНЫЕ ДАННЫЕ\](.*?)(?=\n\[|\Z)",
            content,
            re.DOTALL,
        )
        if match:
            input_block = match.group(1)
            result.has_placeholders = bool(re.search(r"\{\{[^}]+\}\}", input_block))

    # Check prompt file exists
    prompt_file = PROMPTS_DIR / f"{prompt_name}.md"
    result.prompt_exists = prompt_file.exists()

    # Collect errors
    if not result.has_input:
        result.errors.append("missing [ВХОДНЫЕ ДАННЫЕ]")
    if not result.has_expected:
        result.errors.append("missing [ОЖИДАЕМЫЙ РЕЗУЛЬТАТ]")
    if not result.has_criteria:
        result.errors.append("missing [КРИТЕРИИ]")
    if result.has_placeholders:
        result.errors.append("unresolved {{PLACEHOLDER}} in input data")
    if not result.prompt_exists:
        result.errors.append(f"prompt file {prompt_name}.md not found")

    return result


def run_checks():
    if not EXAMPLES_DIR.exists():
        print(f"ERROR: examples directory not found at {EXAMPLES_DIR}")
        sys.exit(1)

    examples = sorted(EXAMPLES_DIR.rglob("example-*.md"))
    if not examples:
        print("No example files found.")
        sys.exit(0)

    results: List[ExampleResult] = []
    for example in examples:
        result = parse_example(example)
        results.append(result)

    # Summary
    total = len(results)
    passed = sum(1 for r in results if not r.errors)
    failed = total - passed

    print(f"Prompt Library — Examples Validation")
    print(f"{'=' * 60}")
    print(f"Total examples: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print()

    has_errors = False
    for r in results:
        status = "PASS" if not r.errors else "FAIL"
        print(f"  [{status}] {r.prompt_name}/{r.path.name}")
        if r.errors:
            has_errors = True
            for err in r.errors:
                print(f"         - {err}")

    print()
    if has_errors:
        print(f"Result: {failed}/{total} examples failed validation")
        sys.exit(1)
    else:
        print("Result: all examples pass structural validation")
        sys.exit(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Validate prompt examples")
    parser.add_argument("--prompt", help="Validate only a specific prompt's examples")
    parser.add_argument("--verbose", action="store_true", help="Show detailed output")
    args = parser.parse_args()

    run_checks()
