---
name: firmware-review
description: "Checklist and failure-analysis procedure for an independent, adversarial review of driver-level bring-up firmware -- register/peripheral-address correctness against primary sources, pin-map fidelity against the actual schematic, safety-critical-logic correctness, and a premise-review pass. Use this whenever reviewing bring-up firmware that was not authored by the reviewer. 日本語: ファームウェアの独立レビュー。"
metadata:
  discipline: firmware
  phase: review
  kind: workflow
---

# Skill: Firmware Review

## Purpose

Checklist and failure-analysis procedure for an **independent**, adversarial
firmware review — the standard operating procedure behind
`.github/agents/firmware-reviewer.agent.md`. Mirrors
`.github/skills/hardware-review/SKILL.md`'s and
`.github/skills/mechanical-review/SKILL.md`'s structure and rigor,
re-derived for driver-level bring-up firmware instead of a schematic or an
enclosure.

## Procedure selection and unchanged gates

Review is read-only: no edits, execution or delegation. Only Hardware Lead
commissions a separate execution-capable non-author for the clean rebuild
and disassembly. Match identity, source revision, input/output hashes,
toolchain, flags and results under `docs/work-execution.md`. Return `BLOCKED`
if independence or required evidence is missing. Return findings and verdict
for Hardware Lead alone to publish unchanged in
`firmware/<board>/<board>-firmware-review.md`. Build/flash procedures are
evidence criteria, never authority to run commands or access devices.

Read [the detailed procedure](references/procedure.md) for the assigned
operation before acting: input extraction, technical checklist, source
cascade, findings and output contracts remain authoritative. Load only the
applicable sections, not every historical example.

Keep Evidence IDs, frozen source/interface revisions and UNKNOWN values.
Preserve independent review, CRITICAL/HIGH loop-backs and human approval.
Firmware work requires the existing firmware-reviewer; it does not replace
hardware Design Complete. WIP - NOT ASSEMBLY READY is distinct from
APPROVED assembly documentation. A Fusion request still requires genuine
native storyboards and published playable video; no substitute renderer.
Do not authorize fabrication, first power-on or flashing from this skill.
