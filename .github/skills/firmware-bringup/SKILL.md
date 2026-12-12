---
name: firmware-bringup
description: "'Standard procedure for writing driver-level firmware bring-up code from a completed schematic: extracting the real pin/interface contract, sourcing register-level facts and any manufacturer-mandated initialization sequences from primary documentation, and honestly disclosing toolchain/compilation status. Use this whenever writing or revising bring-up firmware for a specific board design.' 日本語: ドライバー初期化、ファームウェア立ち上げ。"
metadata:
  discipline: firmware
  phase: design
  kind: workflow
---

# Skill: Firmware Bring-up

## Purpose

Standard procedure for going from a completed (or at least stable)
schematic design document to defensible, register-level driver-bring-up
firmware, with every decision's "why" recorded and every register-level
fact traced to a primary source -- the standard operating procedure behind
`.github/agents/firmware-engineer.agent.md`. Mirrors
`.github/skills/schematic-design/SKILL.md`'s and
`.github/skills/enclosure-design/SKILL.md`'s evidence-and-rationale
discipline, re-derived for firmware.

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

- [embedded-build-flash](../../../plugins/hardware-maker-toolkit/skills/embedded-build-flash/SKILL.md)
