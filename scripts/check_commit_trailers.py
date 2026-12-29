#!/usr/bin/env python3
"""Audit Git commits for required Assisted-by/Co-authored-by and Signed-off-by trailers."""

import argparse
import re
import subprocess
import sys

ZERO_SHA = "0" * 40
# Match standard trailer lines case-insensitively at line start
ASSISTED_RE = re.compile(r"(?im)^(Assisted-by|Co-authored-by):\s+\S.+$")
SIGNOFF_RE = re.compile(r"(?im)^Signed-off-by:\s+\S.+\s+<[^@\s]+@[^@\s]+>$")


def validate_commit_message(sha: str, message: str) -> list[str]:
    errors: list[str] = []
    if not ASSISTED_RE.search(message):
        errors.append(f"{sha}: missing 'Assisted-by:' or 'Co-authored-by:' trailer")
    if not SIGNOFF_RE.search(message):
        errors.append(f"{sha}: missing valid 'Signed-off-by: Name <email>' trailer")
    return errors


def load_git_commits(base: str, head: str) -> list[tuple[str, str]]:
    # Exclude merge commits so GitHub-generated merges do not trigger false failures
    rev_range = head if base == ZERO_SHA else f"{base}..{head}"
    cmd = ["git", "log", "--no-merges", "--format=%H%x1f%B%x1e", rev_range]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"git log failed ({proc.returncode}): {proc.stderr.strip()}")
    commits: list[tuple[str, str]] = []
    for record in proc.stdout.split("\x1e"):
        record = record.strip()
        if not record or "\x1f" not in record:
            continue
        sha, body = record.split("\x1f", 1)
        commits.append((sha.strip()[:12], body))
    return commits


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify required Git commit trailers.")
    parser.add_argument("--base", help="Base git ref/SHA (uses full head history if all zeros)")
    parser.add_argument("--head", default="HEAD", help="Head git ref/SHA (default: HEAD)")
    parser.add_argument("--stdin", action="store_true", help="Validate a single commit message from stdin")
    args = parser.parse_args()
    if args.stdin:
        commits = [("stdin", sys.stdin.read())]
    elif args.base:
        try:
            commits = load_git_commits(args.base, args.head)
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    else:
        print("ERROR: Provide --base <ref> or --stdin.", file=sys.stderr)
        return 1
    if not commits:
        print("PASS: No non-merge commits in range to audit.")
        return 0
    errors: list[str] = []
    for sha, body in commits:
        errors.extend(validate_commit_message(sha, body))
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(f"PASS: Audited {len(commits)} commit(s); all required trailers present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
