---
name: kicad
description: Produce structured evidence from existing KiCad schematics, PCBs and Gerbers, and coordinate native ERC/DRC and connectivity checks. Use for native-file analysis or a bounded verification run, not for component selection, design ownership or a release verdict.
metadata:
  github-path: skills/kicad
  github-pinned: 6b9767e19979cdef91631573753b1547efdbeab9
  github-ref: 6b9767e19979cdef91631573753b1547efdbeab9
  github-repo: https://github.com/aklofas/kicad-happy
  github-repo-id: "1176559390"
  github-tree-sha: 8fad48597c4b126558649d32396529d9ac0c6146
---

# KiCad evidence collection

This project entrypoint adapts the pinned MIT-licensed kicad-happy runtime.
The repository's evidence, ownership and human gates remain authoritative.
Use [the upstream reference](UPSTREAM.md) only for applicable command/schema
details, not its optional whole-team, sourcing or ordering workflow.
See [the source lock](../kicad-happy.lock.json) and [license](../KICAD-HAPPY-LICENSE).

## Before a run

1. Use the bounded task in [work-execution](../../../docs/work-execution.md).
   Identify the authoritative schematic or generator, all child sheets,
   project/rule/library files and the matching PCB revision. Freeze inputs
   and record hashes; report missing inputs instead of guessing.
2. Confirm Python 3.10+, `kicad-cli version`, and each needed command's
   `--help` on the execution host. A configured MCP project does not prove
   any MCP tool is connected. Never infer live availability from old reports.
3. Write to a fresh declared `.agent-work/<task>/` directory, not a designer's
   live files. Use an isolated input copy when tools create adjacent caches.
   Keep manufacturer PDFs and extraction caches in ignored local storage;
   never copy them into tracked hardware directories.

## Evidence, not a verdict

From the repository root, replace example paths with the frozen inputs:

```sh
python3 .github/skills/kicad/scripts/analyze_schematic.py path/to/design.kicad_sch --output .agent-work/circuit-check/schematic.json
python3 .github/skills/kicad/scripts/analyze_pcb.py path/to/design.kicad_pcb --full --schematic .agent-work/circuit-check/schematic.json --output .agent-work/circuit-check/pcb.json
```

Create the scoped output directory first. Use `--schema` before interpreting
an unfamiliar JSON shape. Record parser warnings, diagnostics, missing
datasheet coverage, heuristic confidence and skipped checks.

- Separately run native `kicad-cli sch erc`, schematic netlist export and
  `kicad-cli pcb drc` when the bounded question requires them. Check the
  installed version's options, capture reports and violation counts, and use
  its violation-exit-code option when supported. A zero process exit alone
  is not proof of zero violations; analyzer findings are not native ERC/DRC.
- Compare canonical pin-to-net connectivity before/after an edit. Presentation
  cleanup must not change it; an intentional electrical delta must be explicit.
- Inspect rendered sheets/PCB views as well as structured data. Do not infer
  readability, footprint fidelity or functional correctness from ERC/DRC alone.
- Use `datasheets` for manufacturer evidence and `spice` only for applicable
  commissioned simulations. The optional EMC and distributor skills are not
  installed; disclose that gap instead of inventing tools or installing them.
- Missing required capability is `BLOCKED`; an inapplicable check is
  `NOT_RUN` with a reason, never `PASS`. Neither status changes the review
  verdict vocabulary or the Design Complete gate.

Return source/output hashes, tool versions, commands, exit codes, raw report
paths, measured results and limitations. Hardware Reviewer independently
interprets this evidence using `hardware-review`. Do not export issues,
write shared ledgers, waive violations or declare fabrication readiness.
