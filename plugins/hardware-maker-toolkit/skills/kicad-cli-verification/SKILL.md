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

Obtain the exact schematic/PCB/project files, their hashes, expected nets and
acceptance criteria. Work on an authorized copy, keeping project libraries
and relative paths intact. Never change the design to make a report pass.

## Procedure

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
4. Inspect violations, warnings, exclusions, unrouted items and net connectivity
   against the declared criteria. BOM rows do not establish electrical suitability.
5. If an existing MCP operation fails, record its exact error and use a verified
   equivalent CLI path; do not report the MCP as working because the CLI works.

## Output

Record tool version, input hashes, exact commands, exit codes, report paths,
counts by severity, exclusions, expected-versus-actual nets and unresolved gaps.
Distinguish tool failure, detected violations and successful execution. ERC/DRC
cannot establish thermal, mechanical, firmware or physical safety approval.

Reference: [KiCad CLI manual](https://docs.kicad.org/10.0/en/cli/cli.html).
