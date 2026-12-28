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

Standard procedure for going from a populated `hardware/mechanical-interface.md`
to a defensible, physically buildable enclosure design, with every dimension's
"why" recorded — the standard operating procedure behind
`.github/agents/mechanical-lead.agent.md`. Scoped to the Phase 1 subset only
(`docs/architecture-evolution.md` §10/§13): spatial layout, PCB mounting,
connector accessibility, component-height clearance, internal clearance,
fastener placement, wall thickness, assembly order, basic print-fit
tolerance, and basic manufacturability/3D-printability.

## Preconditions

- `hardware/mechanical-interface.md` is populated (or you populate it
  yourself as the first step — see `.github/agents/mechanical-lead.agent.md`,
  "Populating hardware/mechanical-interface.md") with at least: board
  outline, mounting hole positions, max component height (top+bottom), and
  connector locations. Any field you cannot confirm is `UNKNOWN`/
  `ASSUMPTION`/`ESTIMATE`, never a silent guess
  (`.github/instructions/mechanical-design.instructions.md`).
- Discover current model/animation/save/export capabilities using
  `.github/skills/mechanical-visualization/SKILL.md`; do not treat a
  historical no-CAD observation as current. Source/text-only output is
  an honest WIP fallback, not a completed assembly package.

## Procedure

1. **Confirm the interface data.** Read `hardware/mechanical-interface.md` in
   full. For UNKNOWN dependencies, route source investigation or a concrete
   alternative through Hardware Lead; stop relying on that value, not all
   WIP evidence generation. Preserve human architecture/safety decisions
   (`docs/architecture.md` §10); do not substitute a guessed number.
2. **Fix the enclosure's overall envelope first, serially**: outer
   dimensions, wall split (lid/base), wall thickness. This is the mechanical
   equivalent of fixing shared rails/ground/pins before sub-block design in
   `.github/skills/schematic-design/SKILL.md` — later checklist items depend
   on this being stable.
3. **Design against the full mandatory checklist** — see
   `.github/agents/mechanical-lead.agent.md` for the exact list (enclosure/
   spatial layout, PCB mounting, connector accessibility, component-height
   clearance top+bottom, internal clearance/interference, fastener placement,
   wall thickness, assembly order, basic print-fit tolerance, basic
   manufacturability/3D-printability).
4. **State a single, explicit print-fit clearance allowance** (e.g. "+0.2 mm
   per side") and apply it consistently everywhere two parts mate. This is
   the *basic* Phase 1 answer to tolerance — do not attempt a full tolerance
   stack-up analysis (deferred, `docs/architecture-evolution.md` §10/§13).
5. **State a single, explicit manufacturability rule set** you're designing
   against (minimum wall thickness, maximum unsupported overhang angle,
   maximum unsupported bridge span, assumed print material) as an
   `ASSUMPTION` if the human hasn't specified a printer/material — do not
   silently assume one without saying so.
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
10. **Hand off** to the Mechanical Reviewer: source + dimensional table +
    rationale + self-check + revision-linked assembly manifest and open
    UNKNOWN/capability blockers. Request early blocker review even if
    incomplete; APPROVED documentation remains behind independent acceptance,
    Design Complete and named safety gates.

## Handling Mechanical Reviewer findings (loop-back)

Address every CRITICAL/HIGH finding explicitly: fix and record the fix (with
an updated Evidence ID/interface reference if applicable), or state why you
believe it doesn't apply (with evidence) and let the Hardware Lead mediate
rather than unilaterally dismissing it. Log the change in
`validation/change-log.md` (ECO) if the design actually changes, and check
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

## Output

`.scad` file + dimensional-spec table (both under `hardware/mechanical/`) +
design rationale log + self-check results + the WIP assembly evidence
manifest/package in `docs/assembly-evidence.md`, referencing
`hardware/mechanical-interface.md`. Release is a later, explicitly gated state.

## Common failure modes to avoid

- Designing fastener bosses/cutouts before the overall envelope (outer
  dimensions, wall thickness) is fixed — later changes can silently
  invalidate earlier placements.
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
- [ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md)
- [fusion-harness-lab](../../../plugins/hardware-maker-toolkit/skills/fusion-harness-lab/SKILL.md) — check cable paths, bends and access against the same installed revision. A geometric route is not a pin map or assembly approval.
- [fdm-design-for-printing](../../../plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md)

Run `python3 tools/check_mechanical_pcb_sync.py` separately when its
supported PCB/OpenSCAD pair exists. It does not verify all connector openings,
heights, clearances or installed assembly stages.
