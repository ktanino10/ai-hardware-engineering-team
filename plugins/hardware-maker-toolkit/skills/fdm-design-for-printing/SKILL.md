---
name: fdm-design-for-printing
description: Design printable electronics enclosures and brackets with explicit fit, wall, orientation and insert constraints. Use for 筐体の3Dプリント、肉厚、公差、スナップフィット、熱圧入インサート.
metadata:
  discipline: enclosure
  phase: fabrication-assembly
  kind: guide
---

# FDM design for printing

Use this for electronics enclosures and mounting parts, not general decorative
modeling. Keep geometry, slicing process and physical test results separate.

1. Obtain material, nozzle, printer, process, operating temperature, loads and
   mating-part dimensions. Mark missing constraints as unknown.
2. Derive walls, bridges and overhangs from the actual process and material.
   Do not prescribe a universal angle, infill, wall count or fit tolerance.
3. Choose orientation with the real load direction and layer adhesion in mind.
   Check support removal, wiring, tool access and assembly after printing.
4. Treat snap fits and heat-set inserts as interfaces with actual supplier
   geometry and process requirements. Record insertion access, surrounding
   material and electrical isolation; do not infer dimensions from a similar part.
5. Print fit coupons only after authorization, measure them and update the
   process-qualified tolerance. A CAD clearance is not a measured printed fit.
6. Inspect slicer previews for shells, thin walls, support and openings.
   Record slicer/material/profile versions and settings, not just the STL.
7. For structural or safety-critical use, require a sourced load case and
   physical qualification. A render or high infill cannot certify containment.

Output geometry/process constraints, sources, proposed coupons and unresolved
physical verification. Do not send a job to a printer automatically.

References: [OrcaSlicer documentation/source](https://github.com/OrcaSlicer/OrcaSlicer),
[FreeCAD documentation](https://wiki.freecad.org/).
