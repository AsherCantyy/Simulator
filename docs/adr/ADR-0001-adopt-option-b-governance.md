---
id: ADR-0001
title: Adopt Option B Full Governance in Standalone gemini-rd-workflow Repo
status: accepted
date: 2026-12-27
supersedes: none
---

# ADR-0001: Adopt Option B Full Governance in Standalone gemini-rd-workflow Repo

## Context

Hardware-adjacent STM32 R&D requires deterministic guardrails, auditable provenance, and fail-fast CI without risking live firmware files during workflow rollout.

## Decision

Implement Option B (full governance, lineage, and fail-fast CI) inside a standalone local repository (C:\Users\Owner\Documents\GitHub\gemini-rd-workflow) isolated from Google Drive, OneDrive, and C:\Users\Owner\Documents\GitHub\Simulator.

## Consequences

- Positive: Proves AGENTS.md, deny-first MCP/CLI sandboxing, SDD gates, local Git hooks, ADRs, DVC, and CI stages safely before any selective porting to Simulator.
- Tradeoffs / Risks: Requires porting proven templates and CI workflows into Simulator in a later human-approved step.

## References

- AGENTS.md (v1.0.0)
- docs/sdd/README.md
