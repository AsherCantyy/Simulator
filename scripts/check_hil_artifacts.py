#!/usr/bin/env python3
"""Validate Stage 6 manual HIL bench checklist templates and completed sign-off reports."""

import argparse
from pathlib import Path
import re
import sys

DEFAULT_TEMPLATE = Path("docs/hil/HIL_BENCH_CHECKLIST_TEMPLATE.md")
REQUIRED_FIELDS = (
    "run_id",
    "date_utc",
    "operator",
    "commit_sha",
    "firmware_sha256",
    "hardware_rev",
    "result",
    "artifacts_dir",
)
VALID_RESULTS = {"PASS", "FAIL", "PENDING"}
PLACEHOLDER_VALUES = {"", "TBD", "TODO", "NONE", "N/A", "UNKNOWN", "<unset>"}
REQUIRED_SECTIONS = (
    "## Pre-Power Safety Checks",
    "## Power-Up & Boot",
    "## Sensor/Actuator Sanity",
    "## Fault-Injection & Watchdog Checks",
    "## Artifact Capture Manifest",
    "## Human Sign-Off",
)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
COMMIT_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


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


def validate_hil_document(path: Path, template_mode: bool = False) -> list[str]:
    if not path.is_file():
        return [f"{path}: file not found"]

    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        return [f"{path}: missing or unclosed YAML frontmatter (--- ... ---)"]

    errors: list[str] = []
    for field in REQUIRED_FIELDS:
        if field not in fm or not fm[field].strip():
            errors.append(f"{path}: missing required frontmatter field '{field}'")

    result_val = fm.get("result", "").strip().upper()
    if result_val and result_val not in VALID_RESULTS:
        errors.append(f"{path}: invalid result '{result_val}' (expected {sorted(VALID_RESULTS)})")

    date_val = fm.get("date_utc", "").strip()
    if date_val and not DATE_RE.match(date_val):
        errors.append(f"{path}: invalid date_utc '{date_val}' (expected YYYY-MM-DD)")

    headings = {line.strip() for line in text.splitlines()}
    for section in REQUIRED_SECTIONS:
        if section not in headings:
            errors.append(f"{path}: missing required section heading '{section}'")

    if template_mode:
        return errors

    if result_val != "PASS":
        errors.append(f"{path}: result must be PASS for Stage 6 gate sign-off (got '{result_val or '<unset>'}')")

    for field in ("run_id", "operator", "commit_sha", "firmware_sha256", "hardware_rev", "artifacts_dir"):
        val = fm.get(field, "").strip()
        if val.upper() in PLACEHOLDER_VALUES:
            errors.append(f"{path}: field '{field}' is missing or placeholder ('{val or '<empty>'}')")

    commit_sha = fm.get("commit_sha", "").strip()
    if commit_sha and commit_sha.upper() not in PLACEHOLDER_VALUES and not COMMIT_RE.match(commit_sha):
        errors.append(f"{path}: invalid commit_sha '{commit_sha}' (expected 7-40 hex characters)")

    fw_sha = fm.get("firmware_sha256", "").strip()
    if fw_sha and fw_sha.upper() not in PLACEHOLDER_VALUES and not SHA256_RE.match(fw_sha):
        errors.append(f"{path}: invalid firmware_sha256 '{fw_sha}' (expected 64 hex characters)")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Stage 6 manual HIL bench reports and template.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--template", action="store_true", help="Validate template structure (allows PENDING/TBD)")
    group.add_argument("--file", help="Path to a completed HIL sign-off report (requires result: PASS)")
    args = parser.parse_args()

    target = DEFAULT_TEMPLATE if args.template else Path(args.file)
    errors = validate_hil_document(target, template_mode=args.template)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    mode_label = "template" if args.template else "completed HIL report"
    print(f"PASS: Validated {mode_label} '{target}'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
