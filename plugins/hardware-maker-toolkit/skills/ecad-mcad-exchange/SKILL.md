---
name: ecad-mcad-exchange
description: Exchange PCB STEP geometry with enclosure CAD and measure mounts, connector openings and clearances. Use for 基板と筐体の整合、STEP連携、取付穴、コネクタ開口.
compatibility: KiCad CLI 10.0.1 pcb export step plus a verified FreeCAD 1.x, CadQuery 2.x or build123d 0.14 import/measurement path. Confirm exact release options.
metadata:
  discipline: enclosure
  phase: verification
  kind: tool
---

# ECAD-MCAD exchange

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

Output both source revisions, transform, numerical expected/actual/delta values,
missing models, report hashes and remaining checks. Preserve the original
design; a failure routes back to its owner rather than silently resizing CAD.

Reference: [KiCad STEP export](https://docs.kicad.org/10.0/en/cli/cli.html).
