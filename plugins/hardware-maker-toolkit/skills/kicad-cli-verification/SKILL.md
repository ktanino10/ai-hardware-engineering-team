---
name: kicad-cli-verification
description: Verify schematics and PCBs using actual KiCad CLI ERC, DRC, BOM and netlist reports. Use for 回路チェック、基板検証、ERC、DRC、ネットリスト確認.
compatibility: KiCad CLI 10.0.1 command surface verified; inspect version and subcommand help each session. Older or newer releases require separate verification.
metadata:
  discipline: electrical
  phase: verification
  kind: tool
---

# KiCad CLI verification

## Inputs

Identify the exact project, schematic sheets, libraries and applicable PCB
by path, revision and SHA-256. Obtain expected components, nets and pin
connections from the design requirements before comparing results.

This skill grants no tools. Only an authorized runner may execute commands,
on a copy with libraries and relative paths intact. A read-only reviewer
inspects supplied evidence instead; do not rerun checks, change permissions
or edit the design to make a report pass.

## Procedure for an authorized runner

1. Run `kicad-cli version` and inspect the intended subcommand with `--help`.
   Record missing executables or unsupported flags explicitly.
2. For the verified 10.0.1 surface, run:

   ```sh
   kicad-cli sch erc --format json --severity-all --exit-code-violations -o erc.json board.kicad_sch
   kicad-cli pcb drc --format json --severity-all --exit-code-violations -o drc.json board.kicad_pcb
   kicad-cli sch export netlist -o board.net board.kicad_sch
   kicad-cli sch export bom -o bom.csv board.kicad_sch
   ```

   Use actual filenames. Select schematic parity only when the matching
   schematic and project can be resolved. Do not use `--save-board` on originals.
3. Save the exit code and stdout/stderr of each command independently.
   A report can exist even when the command fails. A zero exit without
   `--exit-code-violations` does not establish zero violations.
4. Inspect violations, warnings, exclusions and unrouted items against the
   declared criteria. BOM rows do not establish electrical suitability.

## Connectivity decision

Require the official KiCad CLI netlist or a report traceable to that export
with the same input hashes, command, tool version, output hash and endpoint
data. MCP is optional and advisory only. Even on `success: true`, compare
its results with the native export and the expected design. Neither an MCP
connection, a successful command nor ERC alone establishes connectivity.

Compare component identities, net names and **each net's set of endpoints**
(reference designator and pin number). Preserve sheet scope and report
missing, extra or moved endpoints. Swapping pins between nets can leave
every count unchanged. Apply the blocking conditions before reporting a match.

| Evidence | Decision for the affected claim |
|---|---|
| Missing native evidence or expected connections | BLOCKED: identify the missing export, report or expectation. |
| Missing or different input hashes across the compared results | BLOCKED: request evidence for the same frozen inputs. |
| Equal counts but different endpoints | BLOCKED: show the affected nets and pin differences. |
| Any unresolved discrepancy among expectations, native data and supplied MCP results | BLOCKED: preserve both sides and identify the next check. |
| No MCP result or an unavailable operation | Use matching native evidence against expectations; record absence or the exact error. |
| All required comparisons agree | Report only the observed connectivity agreement, not design approval. |

Do not discard a conflicting result to take the no-MCP path. Route missing
checks to an authorized runner; only new, traceable evidence can clear a hold.

## Output

Record runner, tool version, input and output hashes, exact commands, exit
codes, report paths, counts by severity, exclusions, component/net/endpoint
differences, the affected claim and unresolved gaps.
Distinguish tool failure, detected violations and successful execution. ERC/DRC
cannot establish thermal, mechanical, firmware or physical safety approval.

Reference: [KiCad CLI manual](https://docs.kicad.org/10.0/en/cli/cli.html).
