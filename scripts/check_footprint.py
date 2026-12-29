#!/usr/bin/env python3
"""Enforce STM32 Flash/RAM footprint budgets and linker map presence from arm-none-eabi-size."""

import argparse
import json
import os
import re
import sys

# Matches Berkeley size output row: text  data  bss  dec  hex  filename
BERKELEY_ROW_RE = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+[0-9a-fA-F]+\s+(.+?)\s*$")


def parse_berkeley_size(raw: str) -> tuple[int, int, int, str]:
    """Return (text, data, bss, elf_name) from the first valid Berkeley size row."""
    for line in raw.splitlines():
        match = BERKELEY_ROW_RE.match(line)
        if match:
            return int(match.group(1)), int(match.group(2)), int(match.group(3)), match.group(5)
    raise ValueError("no valid Berkeley size output row found on stdin")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Flash/RAM footprint and linker map file.")
    parser.add_argument("--budget", default="configs/footprint-budget.json", help="Path to budget JSON")
    parser.add_argument("--map-file", default="", help="Path to generated linker .map file")
    parser.add_argument("--require-map", action="store_true", help="Fail if --map-file is missing or empty")
    args = parser.parse_args()

    with open(args.budget, "r", encoding="utf-8") as fh:
        budget = json.load(fh)

    flash_max = int(budget["flash_max_bytes"])
    ram_max = int(budget["ram_max_bytes"])
    warn_pct = float(budget.get("warn_percent", 85.0))
    target = str(budget.get("target", "unknown"))
    if flash_max <= 0 or ram_max <= 0:
        print("FAIL: flash_max_bytes and ram_max_bytes must be positive integers", file=sys.stderr)
        return 1

    try:
        text_b, data_b, bss_b, elf_name = parse_berkeley_size(sys.stdin.read())
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    # Initialized .data resides in Flash and copies to RAM at startup; .bss occupies RAM only
    flash_used = text_b + data_b
    ram_used = data_b + bss_b
    flash_pct = (flash_used / flash_max) * 100.0
    ram_pct = (ram_used / ram_max) * 100.0

    print(f"TARGET={target} ELF={elf_name}")
    print(f"FLASH={flash_used}/{flash_max} bytes ({flash_pct:.1f}%)")
    print(f"RAM={ram_used}/{ram_max} bytes ({ram_pct:.1f}%)")

    errors: list[str] = []
    if args.require_map:
        if not args.map_file or not os.path.isfile(args.map_file):
            errors.append(f"missing required linker map file: {args.map_file or '<unset>'}")
        else:
            map_size = os.path.getsize(args.map_file)
            if map_size <= 0:
                errors.append(f"linker map file is empty: {args.map_file}")
            else:
                print(f"MAP={args.map_file} ({map_size} bytes)")

    if flash_used > flash_max:
        errors.append(f"Flash exceeded budget by {flash_used - flash_max} bytes")
    elif flash_pct >= warn_pct:
        print(f"WARN: Flash usage ({flash_pct:.1f}%) reached warning threshold ({warn_pct:.1f}%)")

    if ram_used > ram_max:
        errors.append(f"RAM exceeded budget by {ram_used - ram_max} bytes")
    elif ram_pct >= warn_pct:
        print(f"WARN: RAM usage ({ram_pct:.1f}%) reached warning threshold ({warn_pct:.1f}%)")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print("PASS: Flash/RAM footprint and map gate satisfied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
