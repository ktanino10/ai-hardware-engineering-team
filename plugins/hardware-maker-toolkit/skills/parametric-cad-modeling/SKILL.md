---
name: parametric-cad-modeling
description: Model electronics enclosures, brackets and mounts with parameterized CAD and numerical export checks. Use for 筐体設計、ブラケット、取付部、パラメトリックCAD.
compatibility: build123d 0.14 API or CadQuery 2.x; verify installed version and STEP/STL/3MF export APIs independently. Neither package is installed automatically.
metadata:
  discipline: enclosure
  phase: design
  kind: tool
---

# Parametric CAD modeling

## Inputs

For board and enclosure work, use the interface record from
[ECAD-MCAD exchange](../ecad-mcad-exchange/SKILL.md). Start there if the
physical boundaries are undecided. Model only supported features; preserve
fixed dimensions, revisions and assumptions. Use millimeters explicitly.
Leave unknown mounts, component envelopes and access gaps unresolved
rather than giving them default dimensions.

## Procedure

1. Choose the already available build123d or CadQuery runtime and record its
   version. Keep parameters, axes, origin and transformations explicit.
2. Model a simple fixture before the real enclosure. For example, a synthetic
   40 x 30 x 2 mm bracket has an analytical solid volume of 2400 mm^3 before
   holes. These are test inputs, not recommended design dimensions.
3. Build named solids for the bracket, board and connector mating envelopes.
   Apply sourced clearances, retention and tool/wiring access requirements.
4. Check valid solids, bounding boxes, volume and boolean intersection volume
   for relevant pairs. Set acceptance tolerances before inspecting the result;
   distinguish intentional contact from forbidden overlap.
5. Export STEP for exact geometry and STL/3MF for mesh consumers using APIs
   confirmed for the running release. build123d uses `export_step`,
   `export_stl` and `Mesher` for 3MF; CadQuery has separate exporter APIs.
6. Reimport the output and check dimensions and placement. STL carries no unit
   metadata: record its assumed mm scale. A mesh does not retain parametric history.

Output the source script, parameters, version, hashes, numerical comparisons and
reopen results. Geometric fit and an export are not structural or assembly approval.

References: [build123d import/export](https://build123d.readthedocs.io/en/stable/how_to/import_export.html),
[CadQuery import/export](https://cadquery.readthedocs.io/en/latest/importexport.html).
