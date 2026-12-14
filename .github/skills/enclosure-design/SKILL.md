---
name: enclosure-design
description: "Design or revise a physically buildable enclosure from sourced interfaces, with early WIP installed/per-stage assembly evidence, real mounting/wiring/tool access and Fusion assembly planning before final readiness. Use whenever creating or revising a mechanical assembly, enclosure, or its physical interfaces; verify tooling at runtime. 日本語: 筐体設計、機械組立。"
metadata:
  discipline: enclosure
  phase: design
  kind: workflow
---

# Skill: Enclosure Design

## Purpose

Plan the physical interface and, when commissioned, turn its supported
constraints into a buildable enclosure design, with every dimension's
"why" recorded — the standard operating procedure behind
`.github/agents/mechanical-lead.agent.md`. Scoped to the Phase 1 subset only
(`docs/architecture-evolution.md` §10/§13): spatial layout, PCB mounting,
connector accessibility, component-height clearance, internal clearance,
fastener placement, wall thickness, assembly order, basic print-fit
tolerance, and basic manufacturability/3D-printability.

## Planning entry

Use the starting point and handoff in
[ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md).
Start from requirements even without a PCB, populated interface or CAD
runtime. Mechanical Lead maintains `hardware/mechanical-interface.md`;
preserve fixed features and distinguish sourced dimensions, derived limits,
assumptions and `UNKNOWN` fields. Pass board-space constraints to PCB
Engineer through Hardware Lead and incorporate returned facts in that
same record. A planning-only task ends with the proposed record, options
and next checks, not a model, STEP file or fit verdict.

## Geometry and assembly evidence

For commissioned geometry, verify model/animation/save/export capabilities
using `.github/skills/mechanical-visualization/SKILL.md`. A missing tool
limits the corresponding output, not the initial planning step.

1. **Confirm the interface data.** Read `hardware/mechanical-interface.md` in
   full. For UNKNOWN dependencies, route source investigation or a concrete
   alternative through Hardware Lead; stop relying on that value, not all
   WIP evidence generation. Preserve human architecture/safety decisions
   (`docs/architecture.md` §10); do not substitute a guessed number.
2. **Respect the selected constraints.** Develop only open enclosure
   features. Check the internal and external limits against the board and
   its service paths. Hold conflicts and return options; never silently
   change an existing envelope, mounting pattern or approved board.
3. **Design against the full mandatory checklist** — see
   `.github/agents/mechanical-lead.agent.md` for the exact list (enclosure/
   spatial layout, PCB mounting, connector accessibility, component-height
   clearance top+bottom, internal clearance/interference, fastener placement,
   wall thickness, assembly order, basic print-fit tolerance, basic
   manufacturability/3D-printability).
4. **Document the process-supported print-fit allowance** and apply it
   consistently at the relevant mating surfaces. An unspecified allowance
   remains `UNKNOWN`, not a default. Do not attempt a full tolerance
   stack-up analysis (deferred, `docs/architecture-evolution.md` §10/§13).
5. **State the process basis** for wall, overhang and bridge limits.
   Separate proposed process assumptions from measured capabilities.
   If material or printer data is missing, leave dependent dimensions
   `UNKNOWN` and request the relevant process evidence.
6. **Record the "why" for every dimension**, tied to a
   `hardware/mechanical-interface.md` row, an Evidence ID (for any mechanical
   part's manufacturer spec, e.g. a heat-set insert — reuse
   `.github/skills/datasheet-analysis/SKILL.md` and the `DS-<CATEGORY>-<NNN>`
   scheme), or an explicit `ASSUMPTION`/`ESTIMATE`.
7. **Produce the parametric artifact**: an OpenSCAD-syntax `.scad` file under
   `hardware/mechanical/`, every dimension as a named variable — plus a
   structured `Parameter | Value | Unit | Source/Rationale` Markdown table as
   the always-readable fallback. Do not claim it has been rendered/previewed
   unless a verified-connected tool actually did so.
8. **Plan and inspect the build before final readiness.** Use
   `.github/skills/mechanical-visualization/SKILL.md` and
   `docs/assembly-evidence.md` to generate WIP instructions, component/
   coordinate mapping, full installed and per-stage evidence, and requested
   Fusion Animation. Include populated/mated electronics, all required
   sensors/boards/drivers/power, motors/hubs/swept envelopes, mounting/
   insulation, fasteners, retained wiring and insertion/seating/removal/
   tool access. Record unknowns and path-check limits, not cosmetic
   installed-pose fixes. Visualization cannot silently change this design.
9. **Self-check against the Mechanical Reviewer's checklist**
   (`.github/skills/mechanical-review/SKILL.md`) before handing off — the
   goal is to catch the obvious issues yourself so independent review finds
   the subtler ones, not to skip review.
10. **Hand off** via Hardware Lead for independent review: source + dimensional table +
    rationale + self-check + revision-linked assembly manifest and open
    UNKNOWN/capability blockers. Request early blocker review even if
    incomplete; APPROVED documentation remains behind independent acceptance,
    Design Complete and named safety gates.

## Handling Mechanical Reviewer findings (loop-back)

Address every CRITICAL/HIGH finding explicitly: fix and record the fix (with
an updated Evidence ID/interface reference if applicable), or state why you
believe it doesn't apply (with evidence) and let the Hardware Lead mediate
rather than unilaterally dismissing it. For a design change, return a
source-linked ECO proposal for `validation/change-log.md` to Hardware Lead
for serial publication; do not edit the ledger yourself. Check
`validation/change-impact-matrix.md`'s existing "Mechanical" impact row if
the fix could ripple back into Electronics.

## Foundational Change Cascade Checklist (revising an existing design)

Whenever you revise an existing enclosure because a foundational physical
fact changed (board size, mounting holes, component heights, connectors),
read and work through every item in
[references/change-cascade.md](references/change-cascade.md) before handoff.
It covers MISS-034, the `.scad` parametric cascade, re-exported binaries,
derived visualizations, measured safety constants, previously accepted risks,
live upstream re-verification and logging deliberately out-of-scope items as
separate findings.

## Geometry output

`.scad` file + dimensional-spec table (both under `hardware/mechanical/`) +
design rationale log + self-check results + the WIP assembly evidence
manifest/package in `docs/assembly-evidence.md`, referencing
`hardware/mechanical-interface.md`. Release is a later, explicitly gated state.

## Common failure modes to avoid

- Finalizing bosses or cutouts against tentative dimensions, or treating
  an early space allocation as proof of fit.
- Stating a print-fit clearance allowance once and then not actually applying
  it at every mating surface.
- Claiming a dimension "should fit" without checking it against the actual
  numbers in `hardware/mechanical-interface.md`.
- Treating your own self-check as a substitute for independent review.
- Implying a CAD tool rendered or validated the design when none is
  connected — say "text/parametric output, not yet rendered" instead.

## Reusable tool procedures (ver2)

Read the needed canonical file directly; no manual plugin install is
required in this repository. These procedures do not replace the gates above.

- [parametric-cad-modeling](../../../plugins/hardware-maker-toolkit/skills/parametric-cad-modeling/SKILL.md)
- [freecad-automation](../../../plugins/hardware-maker-toolkit/skills/freecad-automation/SKILL.md)
- [fdm-design-for-printing](../../../plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md)

Run `python3 tools/check_mechanical_pcb_sync.py` separately when its
supported PCB/OpenSCAD pair exists. It does not verify all connector openings,
heights, clearances or installed assembly stages.
