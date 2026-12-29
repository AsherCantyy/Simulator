# Architecture Decision Records (ADRs)

This directory stores immutable, supersede-only Architecture Decision Records for gemini-rd-workflow.

## Naming & Immutability Policy

- Filename format: ADR-NNNN-short-kebab-slug.md (e.g., ADR-0001-adopt-option-b-governance.md).
- Supersede-Only Rule: Once committed, numbered ADR-NNNN-*.md files are strictly immutable. Never edit, rename, or delete an existing ADR in place.
- Changing a Decision: Create a new numbered ADR (ADR-(N+1)-...) and set supersedes: ADR-NNNN in its YAML frontmatter.
- No Lint Bypass: The CI immutability gate (.github/workflows/adr-immutability.yml) always runs and cannot be skipped via [skip-lint-override].

## Local Verification

Run python scripts/check_adr_immutability.py to validate ADR frontmatter and structure, or pass --base <ref> --head <ref> to audit a Git commit range.
