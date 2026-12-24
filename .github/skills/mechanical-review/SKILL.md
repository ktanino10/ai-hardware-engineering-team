---
name: mechanical-review
description: "Independently review mechanical geometry and revision-linked assembly evidence, including full installed/per-stage fit, retention, wiring, tool access and genuine Fusion native/video deliverables. Use for early WIP blocker reviews as well as final assembly acceptance; incomplete evidence never counts as readiness. 日本語: 機械レビュー、組立の独立確認。"
metadata:
  discipline: enclosure
  phase: review
  kind: workflow
---

# Skill: Mechanical Review

## Purpose

Checklist and failure-analysis procedure for an **independent**, adversarial
mechanical review — the standard operating procedure behind
`.github/agents/mechanical-reviewer.agent.md`. Mirrors
`.github/skills/hardware-review/SKILL.md`'s structure and rigor, re-derived
for mechanical/enclosure concerns instead of electrical ones.

## Procedure selection and unchanged gates

Review is read-only: no edits, execution or delegation. Hardware Lead alone
assigns manifest/sync checks, CAD remeasurement and native/video checks to
a separate execution-capable non-author. Verify identity, revisions,
input/output hashes, settings and raw results per `docs/work-execution.md`.
Return `BLOCKED` for missing independence or required evidence. Return the
scope, findings, limits and verdict for Hardware Lead to publish unchanged
in the shared records and linked `independent_review` report.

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

## Reusable tool procedures (ver2)

Read as evidence criteria only. The linked operations are for the runner,
not permission for the reviewer to execute tools.

- [ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md)
- [fdm-design-for-printing](../../../plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md)

Inspect the independent `tools/check_mechanical_pcb_sync.py` result when
its supported PCB/OpenSCAD pair exists. It does not verify all connector openings,
heights, clearances or installed assembly stages.
