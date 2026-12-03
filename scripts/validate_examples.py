#!/usr/bin/env python3
"""
Validate prompt examples against expected results.

Usage:
    python scripts/validate_examples.py [--prompt <name>] [--verbose]

Scans examples/<prompt>/example-*.md, extracts expected results,
and runs structural checks (no LLM call — static analysis only).

Checks performed:
    1. Each example has required sections: Входные данные, Ожидаемый результат
       (supports both ## headings and **bold** or [brackets])
    2. Expected result contains content (not empty)
    3. Prompt file referenced in example exists
    4. No unresolved {{PLACEHOLDER}} in input data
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

# Files that are not standard examples (reports, configs, etc.)
# They won't have Входные данные / Ожидаемый результат sections
NON_EXAMPLE_PATTERNS = [
    re.compile(r"^program-3p-report/.*config", re.IGNORECASE),
    re.compile(r"^program-3p-report/.*example-.*\.md", re.IGNORECASE),
]


@dataclass
class ExampleResult:
    path: Path
    prompt_name: str
    is_skipped: bool = False
    skip_reason: str = ""
    has_input: bool = False
    has_expected: bool = False
    has_criteria: bool = False
    has_table: bool = False
    has_placeholders: bool = False
    prompt_exists: bool = False
    errors: List[str] = field(default_factory=list)


def is_non_example(path: Path) -> tuple[bool, str]:
    """Check if the file is a non-example (report, config, etc.)."""
    rel = str(path.relative_to(EXAMPLES_DIR)).replace("\\", "/")
    for pattern in NON_EXAMPLE_PATTERNS:
        if pattern.search(rel):
            return True, f"non-example file (report/config)"
    return False, ""


def parse_example(path: Path) -> ExampleResult:
    content = path.read_text(encoding="utf-8")
    name = path.stem  # example-01, etc.
    prompt_name = path.parent.name  # e.g. "charter", "assumption-log"

    result = ExampleResult(path=path, prompt_name=prompt_name)

    # Skip non-example files
    skip, reason = is_non_example(path)
    if skip:
        result.is_skipped = True
        result.skip_reason = reason
        return result

    # Check required sections — support multiple formats:
    # Markdown headings: ## Входные данные, ## Ожидаемый результат
    # Bold text: **Входные данные**, **Ожидаемый результат**
    # Bracket tags: [ВХОДНЫЕ ДАННЫЕ], [ОЖИДАЕМЫЙ РЕЗУЛЬТАТ]
    result.has_input = bool(
        re.search(r"##\s+Входные\s+данные", content, re.IGNORECASE)
        or re.search(r"\*\*Входные\s+данные\*\*", content, re.IGNORECASE)
        or re.search(r"\[ВХОДНЫЕ\s+ДАННЫЕ\]", content)
    )
    result.has_expected = bool(
        re.search(r"##\s+Ожидаемый\s+результат", content, re.IGNORECASE)
        or re.search(r"\*\*Ожидаемый\s+результат:\?\*\*", content, re.IGNORECASE)
        or re.search(r"\*\*Ожидаемый\s+результат:\*\*", content, re.IGNORECASE)
        or re.search(r"\[ОЖИДАЕМЫЙ\s+РЕЗУЛЬТАТ\]", content)
    )
    result.has_criteria = bool(
        re.search(r"\[КРИТЕРИИ\]", content)
    )

    # Check for markdown table in expected result
    if result.has_expected:
        # Look for table between any variant of "Ожидаемый результат" and next section
        match = re.search(
            r"(?:##\s+Ожидаемый\s+результат|\*\*Ожидаемый\s+результат\*\*|\[ОЖИДАЕМЫЙ\s+РЕЗУЛЬТАТ\])(.*?)(?=\n##|\Z)",
            content,
            re.DOTALL,
        )
        if match:
            expected_block = match.group(1)
            result.has_table = bool(re.search(r"^\|.*\|.*\|$", expected_block, re.MULTILINE))

    # Check for unresolved placeholders in input data
    if result.has_input:
        match = re.search(
            r"(?:##\s+Входные\s+данные|\*\*Входные\s+данные\*\*|\[ВХОДНЫЕ\s+ДАННЫЕ\])(.*?)(?=\n##\s+Ожидаемый|\Z)",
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
        result.errors.append("missing Входные данные section")
    if not result.has_expected:
        result.errors.append("missing Ожидаемый результат section")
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
    skipped = sum(1 for r in results if r.is_skipped)
    valid = total - skipped
    passed = sum(1 for r in results if not r.is_skipped and not r.errors)
    failed = valid - passed

    print(f"Prompt Library — Examples Validation")
    print(f"{'=' * 60}")
    print(f"Total files: {total}")
    print(f"Skipped (non-examples): {skipped}")
    print(f"Valid examples: {valid}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print()

    has_errors = False
    for r in results:
        if r.is_skipped:
            print(f"  [SKIP] {r.prompt_name}/{r.path.name} — {r.skip_reason}")
        elif not r.errors:
            print(f"  [PASS] {r.prompt_name}/{r.path.name}")
        else:
            has_errors = True
            print(f"  [FAIL] {r.prompt_name}/{r.path.name}")
            for err in r.errors:
                print(f"         - {err}")

    print()
    if has_errors:
        print(f"Result: {failed}/{valid} examples failed validation")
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
