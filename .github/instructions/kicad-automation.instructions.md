---
description: 'KiCad edits and connectivity decisions need explicit scoped write authorization, an independent pre-frozen expected netlist with bidirectional native-export comparison, independently sourced rules and object-level post-change checks; checker agreement is not sign-off.'
applyTo: 'hardware/schematic/**,hardware/pcb/**'
---

Candidate guidance from [the KiCad MCP case](../../docs/reference-cases/kicad-mcp-jlcpcb.md);
it adds workflow limits only, not design values or scripts. Read it before
any KiCad edit or connectivity/DRC judgment, even outside these paths.

## Write scope

- Default to read-only. Any edit to a KiCad schematic, board, project rules,
  exclusions/severities or a local symbol/footprint library, whether made
  directly, via MCP, CLI or a script, needs an assignment in a dedicated Git
  worktree whose task-contract `writes` (literal files or directories,
  `docs/work-execution.md`) cover it. Confirm the actual write targets stay
  inside them. A local or stdio transport, a connected server or an exposed
  write operation is not authorization. Read-only and reviewer roles stay
  read-only; existing gates are unchanged.
- Confirm the session's actual tool surface each time; do not assume another
  server's profiles, write modes or commands exist.

## Rules for placement and routing

- Before running a router or generator, check each parameter it will use
  against the approved design constraints and the fabricator's published
  rules, recording that source. A tool default, or a board setting the same
  tool wrote, cannot justify itself; DRC then shows only self-consistency.
  Unconfirmed values stay `UNKNOWN` and go to the owning engineer.

## After every batch, retry or replay

- Generators can regenerate UUIDs, so a text diff alone does not prove intent. Check
  both: (a) file state and the Git diff, including new files, for edits
  outside the assigned scope; and (b) actual objects against the baseline:
  outline, placement/side, symbol units and labels, rules and net endpoints,
  looking for unintended duplicates or changes. If the diff size or scope
  cannot be confirmed, the batch is not verified. Then rerun the checks.

## Connectivity decision

1. Before editing, fix an expected netlist from approved, independent design
   sources: every net with its endpoints (sheet path, reference, pin number).
   Never derive it from the edited files, their outputs or the generating
   script or code.
2. Obtain a native KiCad netlist export from the official CLI (see
   [kicad-cli-verification](../../plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md)),
   or a report traceable to that native export: same input and export
   hashes, with its endpoint data. Other parsers' reports do not qualify.
3. Compare both directions, net by net, with a one-to-one mapping that
   keeps each net's identity and an exact endpoint-set match. Any missing,
   extra, swapped, merged or split net, any missing or extra endpoint, any
   insufficient source and any unresolved difference makes the
   connectivity decision `BLOCKED`.
- MCP netlist or parser tools are auxiliary only. A success message or ERC
  alone is never the decision; equal counts can hide swapped endpoints.
  Reviewers without execution rights check the recorded artifacts only. Do
  not assume open PR #85 is merged or configured.

## Not sign-off

- Zero ERC/DRC violations is observed checker agreement, not design review,
  Design Complete, fabrication or physical-operation approval. Existing
  reviewer, ECO and human gates are unchanged.
