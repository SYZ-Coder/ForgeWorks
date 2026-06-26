#!/bin/bash
# pipeline-checklist.sh - Print the SDLC Orchestrator stages as a trackable checklist
# Usage: bash ${CLAUDE_SKILL_DIR}/scripts/pipeline-checklist.sh [feature_name]
set -euo pipefail

FEATURE="${1:-<feature>}"

cat <<EOF
=== SDLC Orchestrator — Feature: $FEATURE ===

Stage 1  [ ] Requirement Analysis      — clarify, acceptance criteria upfront
Stage 2  [ ] Design & API Design       — contract, data model, ADRs, design review
Stage 3  [ ] Implementation Guide       — TDD, implement to contract, small commits
Stage 4  [ ] Pre-Merge Quality         — review + edge hunt + security
Stage 5  [ ] Test Pipeline             — unit + acceptance + integration + edge
Stage 5b [ ] Bug Resolution (if needed)— locate → fix → review → verify
Stage 6  [ ] Regression Acceptance     — verify change, blast radius, acceptance re-check
Stage 7  [ ] Release Ops               — rollout + monitoring + post-deploy health

Shared undercurrent:
         [ ] Change Impact Analysis   — must-run set, blast radius, consumers, risk score

Decision: [ ] SHIP TO PROD   [ ] HOLD — blocked stage: ______

Gate reminders:
  S1: clarifications resolved, acceptance criteria written
  S2: design approved, contract satisfies all acceptance criteria
  S3: TDD, every acceptance criterion has a passing test, lint clean
  S4: no Critical issues, no High security findings, P0 edges covered
  S5: coverage met, acceptance pass, integration green, edges covered
  S6: ACCEPTED, no regressions, prior acceptance scenarios still pass
  S7: released, golden signals stable, KPIs on track, rollback plan tested

Rule: a stage is N/A only if you can say why in one sentence — else run it.
EOF
