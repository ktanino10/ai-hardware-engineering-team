---
name: pcb-layout
description: "Prepare bounded WIP PCB physical interfaces before Design Complete when assembly evidence needs them, then perform full layout, routing and DRC closure from the approved schematic. Use for source-grounded board-envelope/mount/connector planning or schematic-to-layout handoff; keep WIP preparation separate from independently reviewed fabrication release. 日本語: PCB配置配線、基板レイアウト。"
metadata:
  discipline: electrical
  phase: design
  kind: workflow
---

# Skill: PCB Layout

## Purpose

Provide PCB physical facts early enough to resolve assembly interfaces, then
turn a Design-Complete schematic into a physically buildable,
DRC-clean PCB: every symbol has a real footprint, every net is routed with
current-appropriate copper, the stack-up/outline is a justified decision
(not a default), and the fabrication-package inputs (flat BOM, visual
snapshot) are ready for independent review. **Full layout/routing** runs after the
Circuit Engineer's schematic has reached Design Complete
(`docs/architecture.md` §8) and **before** the Hardware Reviewer's
independent PCB-layout review (`docs/architecture.md` §10: "before PCB
fabrication"). The bounded WIP path below runs before that gate without
waiving schematic ownership, source requirements or physical-action holds.

## Procedure selection and unchanged gates

Initial space planning uses
[ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md),
not a preliminary layout. Consume `hardware/mechanical-interface.md` from
Mechanical Lead via Hardware Lead. Preserve fixed features and distinguish
an allowed region from a board outline. Neither a plan nor a fixed board
size supplies the source revision and approvals needed for PCB work.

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

- [pcb-routing-guidelines](../../../plugins/hardware-maker-toolkit/skills/pcb-routing-guidelines/SKILL.md)
- [pcb-fabrication-output](../../../plugins/hardware-maker-toolkit/skills/pcb-fabrication-output/SKILL.md)

Run `python3 tools/check_mechanical_pcb_sync.py` separately when its
supported PCB/OpenSCAD pair exists. It does not verify all connector openings,
heights, clearances or installed assembly stages.
