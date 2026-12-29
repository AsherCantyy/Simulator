# AGENTS.md -- Simulator Governance & CI

- **Version:** `1.0.0`
- **Last Updated:** `2026-12-28`
- **Repository:** `Simulator` (`C:\Users\Owner\Documents\GitHub\Simulator`)
- **Profile:** Option A -- Governance & CI Scaffold (ported from `gemini-rd-workflow` @ `c2654f0`; DVC deferred)

---

## 1. Mission & Workspace Isolation

This repository contains the STM32 motion-simulator C firmware (`actuator.c`/`.h`, `common.h`, `engine.c`/`.h`, `motion_rig.c`/`.h` at the flat repository root) alongside non-firmware governance, hook, and CI scaffolding.

- **Flat Firmware Layout:** Keep the 7 existing root `.c`/`.h` files in place; do NOT move, rename, or delete them for tooling convenience.
- **Cloud-Sync Isolation:** All local repos, STM32CubeIDE/CLion workspaces, and build outputs MUST remain strictly outside Google Drive and OneDrive synced paths.
- **Repo Separation:** `C:\Users\Owner\Documents\GitHub\gemini-rd-workflow` is read-only from this workspace unless explicitly scoped in a separate approved brief.
- **Coursework Isolation:** Never scan, read, or modify isolated coursework folders (`*ELM 4020*`, `*ELM 4310*`, `*Python*`).

---

## 2. Deny-First Tool Permissions

Default agent posture is **READ-ONLY**. Any file write, deletion, shell state change, or network call is **DENIED** unless explicitly authorized in the active task brief (`ALLOWED_WRITE_PATHS`).

| Action Category | Default | Policy / Enforcement |
|---|---|---|
| Read files in-repo | **ALLOW** | Strictly inside repo root; never print secrets or tokens |
| Write docs / templates / configs | **DENY** | Allowed only when path is listed in `ALLOWED_WRITE_PATHS` |
| Edit protected build / firmware files | **DENY** | Hard-blocked (`.c`, `.h`, `.cpp`, `.hpp`, `.ioc`, `.ld`, `.s`, `.S`, `Makefile`, `CMakeLists.txt`, `*.cmake`, `CMakePresets.json`, `dvc.lock`); output manual `EDIT` proposals only |
| Mutate immutable ADRs (`docs/adr/`) | **DENY** | Supersede-only; never edit accepted ADRs in place |
| Run unapproved shell / git pushes | **DENY** | No `git push`, branch protection edits, or credential commands |

### Human-Owned Actions (Never Automate)

- Editing, moving, renaming, or deleting firmware and build files (`.c`, `.h`, `.ioc`, `.ld`, `.s`, `.S`, `Makefile`, `CMakeLists.txt`, `*.cmake`)
- Staging, committing, pushing remotes, and configuring GitHub UI branch protection
- Activating local hooks (`git config core.hooksPath .githooks`)
- Running security configuration audits and configuring DVC (deferred)
- Executing physical HIL bench verification

### Runtime Guardrails

- `MAX_WORKERS: 1` (hard cap `2`; never spawn an internal `@verifier`).
- **Two-Strike Rule:** Stop and report `STATUS: NEEDS_INPUT` after two failed attempts on the same blocker.

---

## 3. Progressive Disclosure Index (Load Only When Needed)

Do not preload deep specifications into context. Read only the reference matching the active task:

| Path | Scope & Purpose | Rollout Stage |
|---|---|---|
| [`docs/sdd/`](docs/sdd/README.md) | Spec-Driven Development templates (6 required fields, 3-tier decision rights) | Phase 1.3 |
| [`.githooks/`](.githooks/README.md) | Local `prepare-commit-msg` & protected-file guardrails | Phase 1.4 |
| [`docs/adr/`](docs/adr/README.md) | Immutable, supersede-only Architecture Decision Records | Phase 2.1 |
| `.github/workflows/` | Fail-fast CI pipeline (Stages 1-4, Stage 6, Stage 7) | Phase 3 |
| [`test/`](test/README.md) | Headless host unit tests (Unity + CMock; `project.yml` targets `.`) | Phase 3 (Stage 3) |
| [`docs/hil/`](docs/hil/README.md) | Manual HIL bench verification checklist & artifact capture template | Phase 3 (Stage 6) |
| [`docs/release/`](docs/release/README.md) | Release manifest & checksum notes | Phase 3 (Stage 7) |
| `configs/` | Static-analysis, deny-first, and footprint budget configs (MCU TBD) | Phase 3 |

*Note: DVC provenance (`.dvc/`, `dvc.yaml`, `dvc.lock`, `docs/dvc/`) is deferred and intentionally omitted.*

---

## 4. Commit Hygiene & Fail-Fast CI Contract

- **Commit Trailers (Required):** Every commit must include `Assisted-by:` (or `Co-authored-by:`) and `Signed-off-by:` trailers (audited in CI).
- **Active CI Order:**
  1. **Stage 1 -- Lint (`<30s`):** `vale`, `markdownlint-cli2` (`.markdownlint-cli2.jsonc`), `lychee`. Manual override `[skip-lint-override]` requires justification, reviewer sign-off, and remediation tracking; ADR immutability and commit trailer audits still run.
  2. **Stage 2 -- Static Analysis:** `cppcheck` only (+ MISRA C addon).
  3. **Stage 3 -- Host Unit Tests:** Unity + CMock (Ceedling via `project.yml`).
  4. **Stage 4 -- Cross-Compile:** CMake/Ninja + `arm-none-eabi-gcc` (`-Wall -Wextra -Werror` + map/Flash/RAM gates); skips cleanly while root `CMakeLists.txt` is absent.
  5. **Stage 6 -- HIL Verification:** Manual human-owned gate.
  6. **Stage 7 -- Release:** Tagged, checksum-verified release with incremental SLSA L2-3 provenance.
- **Explicit Back Burner (Do Not Implement):** Clang-Tidy, GoogleTest, Stage 5 Automated CI Flash, Stage 6 Automated HIL Runner, Full OIDC / SLSA Level 4.

---

## 5. Maintenance Rule

Keep root `AGENTS.md` strictly under **200 lines**. Move detailed procedures into `docs/` and link them in Section 3. Bump the semantic `Version` header on every policy change.
