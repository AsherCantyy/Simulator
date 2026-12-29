#!/usr/bin/env python3
"""Generate a deterministic SHA-256 release manifest JSON for Stage 7 tagged releases."""

import argparse
import glob
import hashlib
import json
from pathlib import Path
import sys

SCHEMA_VERSION = "1.0"
CHUNK_SIZE = 65536


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def resolve_artifacts(patterns: list[str]) -> tuple[list[Path], list[str]]:
    resolved: dict[str, Path] = {}
    errors: list[str] = []
    for raw in patterns:
        if any(ch in raw for ch in "*?["):
            matches = sorted(glob.glob(raw, recursive=True))
            if not matches:
                errors.append(f"artifact glob matched no files: {raw}")
                continue
            for m in matches:
                p = Path(m)
                if not p.is_file():
                    errors.append(f"matched artifact is not a file: {m}")
                    continue
                resolved[p.as_posix()] = p
        else:
            p = Path(raw)
            if not p.is_file():
                errors.append(f"missing artifact file: {raw}")
                continue
            resolved[p.as_posix()] = p
    ordered = [resolved[k] for k in sorted(resolved)]
    return ordered, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Stage 7 SHA-256 release manifest.")
    parser.add_argument("--tag", required=True, help="Release tag (e.g., v0.1.0)")
    parser.add_argument("--commit-sha", required=True, help="Git commit SHA for the release")
    parser.add_argument("--hil-report", default="", help="Reference path to completed Stage 6 HIL report")
    parser.add_argument("--artifacts", nargs="+", required=True, help="Artifact file paths or glob patterns")
    parser.add_argument("--output", required=True, help="Output path for deterministic manifest JSON")
    args = parser.parse_args()

    errors: list[str] = []
    tag = args.tag.strip()
    commit_sha = args.commit_sha.strip()
    hil_report = args.hil_report.strip()

    if not tag:
        errors.append("--tag must not be empty")
    if not commit_sha:
        errors.append("--commit-sha must not be empty")

    artifact_paths, art_errors = resolve_artifacts(args.artifacts)
    errors.extend(art_errors)

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    artifacts_entries = [
        {
            "path": p.as_posix(),
            "sha256": sha256_file(p),
            "bytes": p.stat().st_size,
        }
        for p in artifact_paths
    ]

    manifest = {
        "schema_version": SCHEMA_VERSION,
        "release_tag": tag,
        "commit_sha": commit_sha,
        "hil_report_ref": hil_report,
        "artifacts": artifacts_entries,
    }

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(manifest, indent=2) + "\n"
    out_path.write_text(payload, encoding="utf-8", newline="\n")

    print(f"PASS: Wrote release manifest '{out_path}' with {len(artifacts_entries)} artifact(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
