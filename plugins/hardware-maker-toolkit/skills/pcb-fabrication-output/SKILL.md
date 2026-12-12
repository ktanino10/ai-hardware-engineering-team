---
name: pcb-fabrication-output
description: Export and reconcile PCB Gerbers, drills and fabrication documentation without ordering boards. Use for ガーバー出力、ドリル、基板製造データ、製造前確認.
compatibility: KiCad CLI 10.0.1 pcb export commands; verify gerbers, drill and any optional export flags with --help.
metadata:
  discipline: electrical
  phase: fabrication-assembly
  kind: tool
---

# PCB fabrication output

1. Obtain the exact reviewed board revision, manufacturer requirements and
   release decision. Without authorization prepare only a clearly labeled draft.
2. Inspect `kicad-cli pcb export gerbers --help` and `pcb export drill --help`.
   Export into a fresh directory from a working copy, never mix revisions.
3. Select the actual copper, solder mask, silkscreen, outline and drill outputs
   required by that fabricator. Preserve plated/non-plated distinctions and units.
4. Inspect the generated layers with an available viewer. Reconcile outline,
   hole positions/counts, layer count and orientation against the source board.
   Missing outputs or failed commands are errors, not an empty successful package.
5. Include hashes, board revision, stack-up, finish and any required drawing.
   BOM and placement outputs require their own reconciliation when assembly is
   requested; Gerbers alone do not specify an assembled board.
6. Keep unresolved DRC, waivers and manufacturing assumptions visible.

Return the file manifest, exact commands, exit codes and inspection results.
Do not upload files, place an order or authorize fabrication implicitly.

Reference: [KiCad CLI manual](https://docs.kicad.org/10.0/en/cli/cli.html).
