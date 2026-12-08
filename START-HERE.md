# START HERE — PROJECT FIRE

**Product/system:** PROJECT FIRE — AI-native business operating and mission-execution system  
**Repository:** `HloniHypnotiseMe/PROJECT_FIRE`  
**Default branch recorded in C6 registry:** `master` (verify before work)  
**Last reviewed:** 2026-12-08  
**Evidence basis:** Current README on `master` and C6-Os repository registry.

> Read this file before changing mission parsing, capability search, agent selection, workflow execution, evaluation, memory, revenue modelling or the control-room dashboard.

## 1. Purpose and boundaries

The README describes PROJECT FIRE as a system that discovers, evaluates, validates, designs, builds, launches, sells, operates and optimizes multiple AI-enabled businesses. Its documented architecture uses a canonical GitHub agent library, local development/control/cache, and on-demand lazy activation of agents.

The README's R1,000,000/day figure is explicitly a modeled system-capacity target, not actual revenue. Never present it as achieved revenue.

PROJECT FIRE is an execution/research platform. It must not silently become a competing canonical C6 capability registry, identity authority, payment ledger or tenant authorization system.

## 2. Read in this order

1. This file.
2. `README.md`.
3. Current CLI entry points and command implementations.
4. Registry/index construction and agent materialization logic.
5. Mission parsing, capability search, team assembly, workflow, evaluation and memory implementations.
6. Tests, fixtures, reports and generated artifacts.
7. C6-Os canonical repository/capability registries and Agent-OS contracts when integrating with C6 agents or shared orchestration.

## 3. Documented architecture and commands

The README describes this execution path:

`MISSION → objective parse → capability search → lazy agent selection → team assembly → workflow → execution → evaluation → economic result → memory`

It documents CLI commands for registry build/stats, capability search, mission execution, team materialization, opportunity hunting, evaluation, revenue modelling and a static dashboard. Verify current CLI behavior and dependencies from source and tests before using commands in a production workflow.

## 4. Security and authority

- Treat agent libraries and mission inputs as untrusted content until validated.
- Do not execute generated code, shell commands, external actions or provider calls without explicit permission and risk controls.
- Keep secrets out of registries, reports, prompts, logs and generated artifacts.
- Financial, legal, security, customer-impacting or destructive actions require the applicable human approval boundary.
- Payment truth belongs to RemotePay; mail truth belongs to C6 Mail Services; shared tenant identity/authorization belongs to C6 SaaS Core.
- Reuse C6-Os capability and permission contracts rather than creating competing registries or access rules.

## 5. Change control and verification

- Inspect branch, HEAD, working tree, recent commits, dependencies and tests before editing.
- Preserve modified/untracked work; no reset, clean, overwrite, bulk staging or `git add .`.
- Test registry indexing, search relevance, lazy materialization, mission execution, evaluation and memory persistence independently.
- Verify generated artifacts and reports; do not treat a successful text response as a verified business outcome.
- No production deployment, external execution, destructive actions or customer-impacting changes without explicit approval.

## 6. Current state

- **EXISTS:** repository and documented mission/agent/revenue architecture.
- **WORKS:** verify each CLI capability and its tests before relying on it.
- **VERIFIED:** no runtime verification is asserted by this entry point.
- **LIVE:** not claimed here.
- **NEXT:** reconcile current source and tests with C6-Os/Agent-OS boundaries; record proven CLI and execution capabilities without duplicating canonical registries.

## 7. Completion report

Record exact branch/commit/files, source capabilities reused, tests, execution evidence, approvals, economic outcome evidence, remaining gaps and next action.
