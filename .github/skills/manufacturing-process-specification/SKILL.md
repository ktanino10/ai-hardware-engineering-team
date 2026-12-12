---
name: manufacturing-process-specification
description: "Standard procedure for specifying the additive-manufacturing (FDM/3D-printing) PROCESS parameters -- infill percentage/pattern, wall/perimeter count, print orientation relative to the part's expected load direction, and material choice -- a mechanical part needs to actually achieve the physical properties its CAD design assumes, with explicit priority on safety-critical/structural parts and honest escalation when FDM itself is not an adequate process for the claimed purpose. Use this whenever a mechanical design includes a part whose function depends on real structural/material properties once fabricated, not just CAD-geometric fit. 日本語: 製造条件、造形方向、構造部品。"
metadata:
  discipline: enclosure
  phase: fabrication-assembly
  kind: workflow
---

# Skill: Manufacturing Process Specification

## Purpose

Turn a CAD model's geometric claim (e.g. "this wall is 4.0mm thick, solid")
into a specified, evidence-grounded manufacturing **process** — infill
percentage/pattern, wall/perimeter count, print orientation, material —
that actually gives the fabricated part a defensible chance of having the
physical properties the geometry assumes. This is the standard operating
procedure behind `.github/agents/manufacturing-engineer.agent.md`. It runs
**after** the Mechanical Lead has produced a design (`.scad` file +
dimensional-spec table) and **before** the Mechanical Reviewer's
independent cross-check.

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

- [fdm-design-for-printing](../../../plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md)
