---
description: 'Agent-driven KiCad edits need explicit worktree-scoped write authorization, project-sourced rules and post-replay diff checks; checker agreement is not sign-off.'
applyTo: 'hardware/schematic/**,hardware/pcb/**'
---

Candidate guidance from [the KiCad MCP case](../../docs/reference-cases/kicad-mcp-jlcpcb.md);
it adds workflow limits only, not design values or scripts.

- Default to read-only. Automated (MCP, CLI or script) edits to a KiCad
  schematic or board need an explicit assignment naming the files, made in a
  dedicated Git worktree. A local or stdio transport, a connected server or
  an exposed write operation is not that authorization. Confirm the
  session's actual tool surface each time; do not assume another server's
  profiles, write modes or commands exist.
- Configure any automated placement or routing from the project's actual
  KiCad board/net-class rules and fabricator capability, recording that
  source. A tool or script default is not a design rule.
- After every automation batch, retry or replay, inspect the Git diff
  against the baseline before continuing: unintended duplicates (such as a
  repeated board outline, stacked symbol units or overlapping labels) and
  edits outside the assigned files or rules. Then rerun the applicable checks.
- Decide connectivity by comparing, for each expected net, the expected set
  of reference/pin endpoints with that net in a native KiCad netlist export
  of the same schematic revision (obtain it per
  [kicad-cli-verification](../../plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md)).
  ERC alone is insufficient: a merged net can appear only as a warning, and
  equal net or pin counts can hide swapped endpoints.
- Zero ERC/DRC violations is observed checker agreement, not design review,
  Design Complete, fabrication or physical-operation approval. Existing
  reviewer, ECO and human gates are unchanged.
