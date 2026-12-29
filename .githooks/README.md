# Local Git Hooks

Versioned hooks enforcing Phase 1 commit hygiene and read-only build/firmware guardrails.

## Activation (One-Time Per Clone)

```sh
git config core.hooksPath .githooks
```

## Active Hooks

- `prepare-commit-msg`: Automatically appends `Assisted-by:` and `Signed-off-by:` trailers if missing.
- `pre-commit`: Blocks staged changes to protected firmware/build/provenance files (`.c`, `.h`, `.cpp`, `.hpp`, `.ioc`, `.ld`, `.s`, `.S`, `Makefile`, `CMakeLists.txt`, `*.cmake`, `CMakePresets.json`, `dvc.lock`) and blocks in-place modifications (including renames) to existing ADRs in `docs/adr/`.

## Intentional Human Override (Tier 3 Commits)

For approved human-owned firmware or build-file commits, set `ALLOW_PROTECTED_COMMIT=1` for that single commit command (ADR immutability cannot be bypassed).
