#!/usr/bin/env python3
"""Validate ADR structure and enforce supersede-only immutability on docs/adr/ADR-*.md."""

import argparse
from pathlib import Path
import re
import subprocess
import sys

ADR_DIR = Path("docs/adr")
ADR_FILE_RE = re.compile(r"^ADR-\d{4}-[a-z0-9-]+\.md$")
ADR_ID_RE = re.compile(r"^ADR-\d{4}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ZERO_SHA = "0" * 40
REQUIRED_FIELDS = ("id", "title", "status", "date", "supersedes")
VALID_STATUSES = {"proposed", "accepted", "superseded", "deprecated"}
REQUIRED_HEADINGS = ("## Context", "## Decision", "## Consequences")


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


def validate_adr_file(path: Path, known_ids: set[str]) -> list[str]:
    errors: list[str] = []
    if not ADR_FILE_RE.match(path.name):
        errors.append(f"{path}: filename must match ADR-NNNN-kebab-slug.md")
    text = path.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        return [f"{path}: missing or unclosed YAML frontmatter (--- ... ---)"]
    for field in REQUIRED_FIELDS:
        if not fm.get(field):
            errors.append(f"{path}: missing required frontmatter field '{field}'")
    adr_id = fm.get("id", "")
    if adr_id and not ADR_ID_RE.match(adr_id):
        errors.append(f"{path}: invalid id '{adr_id}' (expected ADR-NNNN)")
    elif adr_id and not path.name.startswith(f"{adr_id}-"):
        errors.append(f"{path}: filename prefix does not match frontmatter id '{adr_id}'")
    status = fm.get("status", "")
    if status and status not in VALID_STATUSES:
        errors.append(f"{path}: invalid status '{status}' (expected {sorted(VALID_STATUSES)})")
    date_val = fm.get("date", "")
    if date_val and not DATE_RE.match(date_val):
        errors.append(f"{path}: invalid date '{date_val}' (expected YYYY-MM-DD)")
    # Verify supersedes points to 'none' or an existing ADR ID (never itself)
    supersedes = fm.get("supersedes", "")
    if supersedes and supersedes.lower() != "none":
        if not ADR_ID_RE.match(supersedes):
            errors.append(f"{path}: invalid supersedes '{supersedes}' (expected 'none' or ADR-NNNN)")
        elif supersedes == adr_id:
            errors.append(f"{path}: ADR cannot supersede itself ({adr_id})")
        elif supersedes not in known_ids:
            errors.append(f"{path}: supersedes target '{supersedes}' not found in {ADR_DIR}")
    lines = {line.strip() for line in text.splitlines()}
    for heading in REQUIRED_HEADINGS:
        if heading not in lines:
            errors.append(f"{path}: missing required heading '{heading}'")
    return errors


def check_diff_lines(diff_lines: list[str]) -> list[str]:
    """Fail if any numbered ADR (docs/adr/ADR-*.md) is modified, deleted, or renamed."""
    errors: list[str] = []
    for raw in diff_lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split("\t")
        status = parts[0]
        paths = parts[1:]
        # Pure addition (A) of a new numbered ADR is permitted
        if status.startswith("A"):
            continue
        for p in paths:
            p_norm = p.replace("\\", "/")
            if p_norm.startswith("docs/adr/") and ADR_FILE_RE.match(Path(p_norm).name):
                errors.append(
                    f"IMMUTABILITY VIOLATION [{status}] {p_norm}: "
                    "existing ADRs cannot be edited, renamed, or deleted (create a superseding ADR)."
                )
    return errors


def get_git_diff_lines(base: str, head: str) -> list[str]:
    # Initial push to an empty branch has an all-zero base SHA; treat all files as newly added
    if base == ZERO_SHA:
        return []
    cmd = ["git", "diff", "--name-status", "--find-renames", base, head, "--", "docs/adr"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"git diff failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout.splitlines()


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate ADR format and immutability.")
    parser.add_argument("--base", help="Base git ref/SHA for immutability diff check")
    parser.add_argument("--head", default="HEAD", help="Head git ref/SHA (default: HEAD)")
    parser.add_argument("--diff-stdin", action="store_true", help="Read git name-status diff from stdin (for tests)")
    args = parser.parse_args()
    if not ADR_DIR.is_dir():
        print(f"ERROR: {ADR_DIR} directory not found.", file=sys.stderr)
        return 1
    adr_files = sorted(
        p for p in ADR_DIR.glob("*.md")
        if p.name not in {"README.md", "ADR_TEMPLATE.md"}
    )
    if not adr_files:
        print(f"ERROR: No numbered ADR files found in {ADR_DIR}.", file=sys.stderr)
        return 1
    known_ids = {p.name[:8] for p in adr_files if ADR_FILE_RE.match(p.name)}
    errors: list[str] = []
    for path in adr_files:
        errors.extend(validate_adr_file(path, known_ids))
    if args.diff_stdin:
        errors.extend(check_diff_lines(sys.stdin.read().splitlines()))
    elif args.base:
        try:
            errors.extend(check_diff_lines(get_git_diff_lines(args.base, args.head)))
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"PASS: Validated {len(adr_files)} ADR file(s) with zero immutability violations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
