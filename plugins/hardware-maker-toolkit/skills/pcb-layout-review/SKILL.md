---
name: pcb-layout-review
description: Independently inspect PCB layout, DRC, current returns and mechanical/manufacturing constraints. Use for PCBレビュー、基板監査、配線の独立確認.
metadata:
  discipline: electrical
  phase: review
  kind: guide
---

# PCB layout review

Use fresh reasoning on the actual board revision rather than accepting the
designer's narrative. Do not modify the reviewed board.

1. Confirm the input hashes, schematic parity, stack-up and frozen constraints.
2. Read actual DRC output, unrouted nets and exclusions. A passed checker is
   only one source of evidence, not the review verdict.
3. Inspect power/current loops, return continuity, decoupling, thermal paths,
   protection, sensitive signals and manufacturer layout recommendations.
   Check that analog feedback and sense paths are kept away from switching-node
   copper per manufacturer layout guidance; report missing guidance rather
   than assuming a spacing.
4. Verify the outline, holes, connectors, height and access against mechanical
   requirements and fabricator clearances. Confirm the edge geometry matches
   the intended board outline, including designed cutouts or panel outlines,
   with no unintended duplicate or overlapping edges; for automated edits,
   compare against the previous revision for out-of-scope changes.
5. Report each concrete defect with location, mechanism, source, impact and
   recommended correction. Distinguish uncertain concerns from demonstrated faults.
6. State what was not inspected or could not be executed. Recheck changed
   geometry/connectivity after corrections, not just the old report counts.

Return source-linked findings and a bounded verdict; use the host project's
severity and approval conventions without assuming any particular framework.

Reference: [KiCad PCB editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html).
