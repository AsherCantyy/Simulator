#!/usr/bin/env python3
"""Validate [skip-lint-override] requests require justification, reviewer sign-off, and remediation."""

import re
import sys

OVERRIDE_TAG = "[skip-lint-override]"
JUSTIFICATION_RE = re.compile(r"(?im)^Justification:\s+\S.+$")
REVIEWER_RE = re.compile(r"(?im)^(Reviewer|Signed-off-by):\s+\S.+$")
REMEDIATION_RE = re.compile(r"(?im)^Remediation:\s+\S.+$")


def evaluate_override(text: str) -> tuple[bool, list[str]]:
    """Return (override_requested, errors). Empty errors means allowed or not requested."""
    if OVERRIDE_TAG.lower() not in text.lower():
        return False, []
    errors: list[str] = []
    if not JUSTIFICATION_RE.search(text):
        errors.append("missing 'Justification: <reason>' line")
    if not REVIEWER_RE.search(text):
        errors.append("missing 'Reviewer: <name>' or 'Signed-off-by: <name>' line")
    if not REMEDIATION_RE.search(text):
        errors.append("missing 'Remediation: <issue/ticket/plan>' line")
    return True, errors


def main() -> int:
    text = sys.stdin.read()
    requested, errors = evaluate_override(text)
    if not requested:
        print("OVERRIDE=false")
        return 0
    if errors:
        for err in errors:
            print(f"FAIL: [skip-lint-override] rejected -- {err}", file=sys.stderr)
        return 1
    print("OVERRIDE=true")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
