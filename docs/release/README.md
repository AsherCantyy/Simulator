# Stage 7 -- Tagged Release & Incremental SLSA L2-3 Provenance

This directory documents **Stage 7 (Tagged Release with Checksum Verification and Incremental SLSA Level 2-3 Provenance)** for `gemini-rd-workflow`.

## Tagged Release Workflow (`v*.*.*`)

1. **Prior Required Gates:** Before creating a release tag (`v*.*.*`), verify all prior gates pass on the target commit:
   - CI Stage 1: Lint (`.github/workflows/ci-stage1-lint.yml`)
   - CI Stage 2: Static Analysis (`.github/workflows/ci-stage2-static-analysis.yml`)
   - CI Stage 3: Host Unit Tests (`.github/workflows/ci-stage3-unit-tests.yml`)
   - CI Stage 4: Cross-Compile Build and Footprint Gate (`.github/workflows/ci-stage4-cross-compile.yml`)
   - Stage 6: Manual HIL Bench Sign-Off (`docs/hil/runs/HIL-*.md` passing `scripts/check_hil_artifacts.py --file`)
2. **Tag or Manual Dispatch:** Push a semver tag matching `v*.*.*` or trigger `.github/workflows/ci-stage7-release.yml` via `workflow_dispatch` with the `tag` input.
3. **Checksum & Manifest Generation:** Run `scripts/generate_release_manifest.py` to emit deterministic SHA-256 digests (`release-manifest.json`) alongside `SHA256SUMS.txt`.
4. **Checksum Verification:** Verify release downloads against `SHA256SUMS.txt` and `release-manifest.json` (`sha256sum -c SHA256SUMS.txt` on Linux/macOS or `Get-FileHash -Algorithm SHA256` on Windows).

## Incremental SLSA Level 2-3 Scope

- **In Scope:** Least-privilege workflow permissions (`contents: write`, `attestations: write`, `id-token: write`), deterministic SHA-256 release manifests linking `release_tag`, `commit_sha`, and `hil_report_ref`, and a provenance attestation step prepared for incremental GitHub Artifact Attestations (`actions/attest-build-provenance`).
- **Deferred (Back Burner):** Full OIDC federation policy automation and SLSA Level 4 supply-chain controls (hermetic reproducible multi-builder attestations and two-party review enforcement) are intentionally out of scope.

## Local Manifest Generator Usage

```bash
python scripts/generate_release_manifest.py \
  --tag v0.1.0 \
  --commit-sha 0123456789abcdef \
  --hil-report docs/hil/runs/HIL-20261227-01.md \
  --artifacts build/firmware/*.elf build/firmware/*.map \
  --output dist/release-manifest.json
```

Missing artifacts or empty `--tag` / `--commit-sha` inputs exit with code `1`.
