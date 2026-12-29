# Stage 6 -- Manual HIL Bench Verification Gate

This directory governs **Stage 6 (Manual Hardware-in-the-Loop Bench Verification)** for `gemini-rd-workflow`. Stage 6 is a human-owned sign-off gate verifying compiled firmware behavior on physical target hardware before release or field deployment.

## Scope & Deferred Automation

- **Human-Owned Gate:** A bench operator executes hardware tests, captures instrumentation evidence, records pass/fail results, and triggers `.github/workflows/ci-stage6-hil-gate.yml` manually via `workflow_dispatch`.
- **Stage 5 Deferred (Back Burner):** Automated CI flashing and automated HIL bench runners remain intentionally out of scope and are not deployed in this repository.

## Required Artifact Evidence per Test Run

Store each completed run report under `docs/hil/runs/HIL-YYYYMMDD-NN.md` (copied from `docs/hil/HIL_BENCH_CHECKLIST_TEMPLATE.md`) and attach or link the following evidence inside `artifacts_dir`:

1. **Firmware Binary Identity:** SHA-256 digest of the flashed `.elf`/`.bin` image plus a reference to the corresponding linker `.map` file.
2. **Source Provenance:** Git commit SHA (`7` to `40` hex characters) built by Stage 4.
3. **Operator Attribution:** Bench operator name, hardware revision, and UTC test date (`YYYY-MM-DD`).
4. **Completed Checklist Table:** Pass/fail observations covering Pre-Power Safety Checks, Power-Up & Boot, Sensor/Actuator Sanity, and Fault-Injection & Watchdog Checks.
5. **Raw Capture References:** Links or relative paths to raw UART console logs, oscilloscope captures, logic-analyzer traces, or bench photos/videos.

## Local & CI Validation

- Verify template structure: `python scripts/check_hil_artifacts.py --template`
- Verify a completed run report: `python scripts/check_hil_artifacts.py --file docs/hil/runs/HIL-YYYYMMDD-01.md`
- Manual CI gate: run the `CI Stage 6 - Manual HIL Gate` workflow in GitHub Actions with `hil_report_path` set to the completed run report. Reports marked `PENDING` or `FAIL`, or missing `operator`, `commit_sha`, or `firmware_sha256`, exit with code `1`.
