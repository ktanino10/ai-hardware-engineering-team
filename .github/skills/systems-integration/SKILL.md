---
name: systems-integration
description: "Standard procedure for resolving a genuine cross-discipline engineering trade-off (Electrical vs. Mechanical vs. Firmware) using verified-constraint-vs-assumption, change cost/risk, validated-work preservation, and ripple-effect criteria, plus the methodology for proactively auditing cross-discipline interface contracts for drift. Use this whenever Hardware Lead's conflict mediation identifies a substantive technical trade-off between disciplines, or when auditing an interface-contract file (e.g. hardware/mechanical-interface.md) against its live upstream Source of Truth. 日本語: 分野間整合、インターフェース監査。"
metadata:
  discipline: cross
  phase: verification
  kind: workflow
---

# Skill: Systems Integration

## Purpose

Turn "two disciplines each have a defensible position and disagree about
which one changes" into a reasoned, evidence-grounded recommendation — the
standard operating procedure behind
`.github/agents/systems-engineer.agent.md`. This is the technical-criteria
layer `docs/workflow.md` §3 (Conflict Resolution / Deadlock Escalation
Protocol) routes into once its own mediation step has confirmed a
disagreement is a genuine cross-discipline engineering trade-off, not a
communication misunderstanding or a missing-evidence gap that mediation alone
already resolves.

This skill also covers the companion activity of proactively auditing an
existing cross-discipline interface contract (e.g.
`hardware/mechanical-interface.md`) for drift against its own upstream Source
of Truth — the failure mode this role exists because of (see Worked example
below) is not "the two sides disagreed openly," it is "the two sides silently
stopped agreeing and nobody noticed."

## Procedure selection and unchanged gates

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

Read the needed canonical file directly; no manual plugin install is
required in this repository. These procedures do not replace the gates above.

- [ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md)

Run `python3 tools/check_mechanical_pcb_sync.py` separately when its
supported PCB/OpenSCAD pair exists. It does not verify all connector openings,
heights, clearances or installed assembly stages.
