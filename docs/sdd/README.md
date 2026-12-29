# Spec-Driven Development (SDD) Governance

Every non-trivial change in this workflow starts with a versioned SDD document in docs/sdd/ (named SDD-NNN-short-slug.md) before implementation begins.

## Required Frontmatter (6 Fields)

1. id -- Unique spec ID (e.g., SDD-001)
2. title -- Concise change title
3. status -- One of draft, proposed, approved, superseded
4. owner -- Responsible human owner
5. decision_tier -- One of tier-1, tier-2, tier-3
6. last_updated -- ISO date (YYYY-MM-DD)

## 3-Tier Decision Rights

| Tier | Scope | Approval Required | Agent Execution Rights |
|---|---|---|---|
| **Tier 1** | Docs, templates, lint configs, non-critical scripts | Self-review + CI pass | May draft & write within ALLOWED_WRITE_PATHS |
| **Tier 2** | CI gates, hooks, host unit tests, interface specs | Explicit human approval before dispatch | May write non-protected files after approval |
| **Tier 3** | Safety-critical firmware/build files (.c/.h/.ioc/.ld/CMake), ADRs, DVC creds, HIL sign-off, GitHub settings | Human-owned execution | Strictly read-only (EDIT proposals only) |

## Local Verification

Run python scripts/validate_sdd.py before opening a pull request. The same check runs automatically in .github/workflows/sdd-gate.yml.
