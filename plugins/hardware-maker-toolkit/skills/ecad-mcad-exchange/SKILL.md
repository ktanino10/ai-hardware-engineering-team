---
name: ecad-mcad-exchange
description: "Plan enclosure-first or PCB-first interfaces, work from fixed PCB dimensions, compare both approaches when undecided, or check two fixed envelopes. Later verify PCB STEP against enclosure CAD. 日本語: 筐体先行、PCB先行、基板先行、基板寸法確定、両方未確定の比較、基板と筐体の干渉確認、STEP連携、取付穴、コネクタ開口。"
compatibility: No PCB file or CAD tool is needed for planning. For later STEP verification, check KiCad CLI 10.0.1 pcb export step options and an available FreeCAD 1.x, CadQuery 2.x or build123d 0.14 import/measurement path.
metadata:
  discipline: enclosure
  phase: requirements
  kind: tool
---

# ECAD-MCAD exchange

## Choose the starting point

Start with the installation constraints and what the owner has actually
fixed. No PCB data, CAD model or STEP export is required to plan. A file is
not a decision. A fixed PCB outline alone counts as **Yes**, even without
holes, placement or stack-up. Keep every other binding constraint in either
direction. Mark missing dimensions, tolerances and clearances **UNKNOWN**;
use symbolic bounds or questions, never invented values or zero by default.

| Enclosure fixed? | PCB outline fixed? | Route | Required result |
|---|---|---|---|
| Yes | No | A: Enclosure-first | Hand off usable PCB regions, keep-outs and height limits, not a chosen board outline. |
| No | Yes | B: PCB-first | Hand off required internal dimensions, supports, openings and outside envelope without resizing the PCB. |
| No | No | Compare A and B | Show both proposals on the same criteria; freeze neither before approval. |
| Yes | Yes | Check both | Preserve both and check fit. Replacing either product changes a fixed constraint. On conflict, identify the constraint, impact and decision owner; hold any change until that owner gives explicit approval. |

### A: From enclosure to board space

1. Map installation boundaries, orientation and external dimensions. Derive
   the internal space from the walls, base, lid and seams; check against any
   specified internal dimensions. Do not subtract walls twice.
2. Locate ribs, bosses, fasteners and openings. Reserve connector mating,
   insertion and removal paths, cable bends and tool access. Apply sourced
   tolerances and clearances on the affected faces.
3. Return the usable outline regions and forbidden zones in the mounting
   plane, with top and bottom height limits by zone and permitted mount and
   connector locations. Leave the actual outline and placement to board work.

### B: From board to enclosure space

1. Preserve the fixed outline and any fixed features. Map thickness, hole
   coordinates and diameters, component heights on both faces, overhangs,
   connector positions and mating directions. Outline-only input leaves the
   other fields open; it does not establish a finished enclosure size.
2. Combine the occupied space with supports, insulation, mated cables,
   insertion/removal and tool paths. Use sourced tolerances and clearances
   to derive the minimum internal spans, support points and opening limits.
3. Add the wall, base, lid and seam allowances to bound the external size.
   Check the installation limits. Report conditional bounds wherever an
   input is still unknown, not a claim of fit.

### Comparing or reconciling

When neither is fixed, work through **both** A and B. Return one row per
approach with the same columns: fixed constraints, adjustable choices,
sources and assumptions, fit risks, likely rework and next check. Recommend
one and explain why, or give a conditional recommendation and identify
the deciding measurement. A preference is not approval.

When both are fixed, compare in a common frame. For each conflict identify
the affected features, size of the shortfall if known and alternatives
with impacts (for example, a permitted orientation change versus a formal
change request). Never silently shrink, move or relax a fixed feature.
Keep the affected decision on hold until resolved by its owner.

## One interface record

Use one shared, versioned record for all routes, including both candidates
when comparing. Record the route and decision status, units, origin, axes,
board faces, datum and installed transform. For each feature include its
owner, fixed or adjustable status, value or range, tolerance, source and
revision, derivation or explicit assumption, unknowns and next check.
Keep proposed limits separate from measured geometry.

Check interference in the installed position and along insertion, mating,
service and removal paths. Distinguish intended contact from clashes and
untested space. Without geometry, list checks as pending; never report
clearance from a plan. Revisit affected checks when either input changes.
Planning alone authorizes no routing, fabrication or assembly.

## Later STEP verification

Use the same record once actual inputs and verified tools are available.
If they are missing, report the gap without blocking initial planning.

1. Freeze the actual PCB and enclosure inputs with hashes. Identify mm units,
   board origin, axes, rotation, board thickness and installed transforms.
2. Inspect `kicad-cli pcb export step --help` and export a working copy.
   Check component-model resolution and missing models. Missing connector bodies
   cannot count as a verified mating or cable envelope.
3. Import STEP into the available CAD tool and verify scale, outline, thickness,
   hole centers and orientation against the PCB source.
   Record which layers the STEP actually represents. A board-only export may
   differ from the nominal full stack thickness; report that delta explicitly,
   without changing the expected thickness or claiming full-envelope agreement.
4. Compare transformed mount centers/counts, connector mating envelopes versus
   openings, and installed component heights versus enclosure clearances.
   Set tolerances from the interface requirements, not from observed discrepancies.
5. Measure relevant minimum distances and intersection volumes. Include cables,
   screws and tool-access envelopes where required; separate unmodeled inputs.
6. Run the host project's existing dimensional pairing checks separately when
   applicable. A scalar outline/hole comparison does not cover all openings,
   heights, wiring or assembly stages.

Update the record with both revisions, transform, expected/actual/delta values,
missing models, report hashes and remaining checks. Preserve the original
design; a failure routes back to its owner rather than silently resizing CAD.

Reference: [KiCad STEP export](https://docs.kicad.org/10.0/en/cli/cli.html).
