#!/usr/bin/env python3
"""Validate SDD YAML frontmatter (6 required fields) and required Markdown headings."""

from pathlib import Path
import re
import sys

SDD_DIR = Path("docs/sdd")
REQUIRED_FIELDS = ("id", "title", "status", "owner", "decision_tier", "last_updated")
VALID_STATUSES = {"draft", "proposed", "approved", "superseded"}
VALID_TIERS = {"tier-1", "tier-2", "tier-3"}
REQUIRED_HEADINGS = (
    "## 1. Objective & Scope",
    "## 2. Requirements & Interfaces",
    "## 3. Decision Rights & Guardrails",
    "## 4. Verification & Acceptance Criteria",
    "## 5. Risks, Rollback & Open Questions",
)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line:
            key, val = line.split(":", 1)
            fields[key.strip()] = val.strip().strip('"' + "'")
    return None


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        return [f"{path}: missing or unclosed YAML frontmatter (--- ... ---)"]
    for field in REQUIRED_FIELDS:
        if not fm.get(field):
            errors.append(f"{path}: missing required frontmatter field '{field}'")
    status = fm.get("status", "")
    if status and status not in VALID_STATUSES:
        errors.append(f"{path}: invalid status '{status}' (expected {sorted(VALID_STATUSES)})")
    tier = fm.get("decision_tier", "")
    if tier and tier not in VALID_TIERS:
        errors.append(f"{path}: invalid decision_tier '{tier}' (expected {sorted(VALID_TIERS)})")
    updated = fm.get("last_updated", "")
    if updated and not DATE_RE.match(updated):
        errors.append(f"{path}: invalid last_updated '{updated}' (expected YYYY-MM-DD)")
    lines = {line.strip() for line in text.splitlines()}
    for heading in REQUIRED_HEADINGS:
        if heading not in lines:
            errors.append(f"{path}: missing required heading '{heading}'")
    return errors


def main() -> int:
    if not SDD_DIR.is_dir():
        print(f"ERROR: {SDD_DIR} directory not found.", file=sys.stderr)
        return 1
    targets = sorted(p for p in SDD_DIR.glob("*.md") if p.name != "README.md")
    if not targets:
        print(f"ERROR: No SDD files found in {SDD_DIR}.", file=sys.stderr)
        return 1
    all_errors: list[str] = []
    for path in targets:
        all_errors.extend(validate_file(path))
    if all_errors:
        for err in all_errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"PASS: Validated {len(targets)} SDD file(s) in {SDD_DIR}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
