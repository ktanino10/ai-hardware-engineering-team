---
description: 'KiCad edits need explicit scoped write authorization, independently sourced rules and object-level post-change checks. Connectivity decisions, including read-only checks, need a pre-frozen independent expected netlist compared bidirectionally with a fresh native export of the exact revision. Checker agreement is not sign-off.'
applyTo: 'hardware/schematic/**,hardware/pcb/**'
---

Guidance from [the KiCad MCP case](../../docs/reference-cases/kicad-mcp-jlcpcb.md),
adopted for the procedure at `7e57a1a4` via [#86](https://github.com/ktanino10/ai-hardware-engineering-team/pull/86) (effective on merge);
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

1. Before the first edit (for a check without edits, before comparison
   starts), fix an expected netlist from approved, independent design
   sources: every net with its endpoints (sheet path, reference, pin number).
   Record the source IDs/revisions and the table's hash or commit at that
   point. Never derive it from the edited files, their outputs or the
   generating script or code.
2. After the last edit or regeneration, re-export the netlist with the
   official CLI (see
   [kicad-cli-verification](../../plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md))
   from the exact revision being judged. Record that commit (if uncommitted,
   the base commit plus the actual snapshot), hashes of every input used
   (all sheets, project and libraries) and the export hash. A report counts
   only if it derives from that native export and carries the same input
   and export hashes and its endpoint data. Other parsers' reports do not
   qualify.
   The decider matches the judged revision and input hashes to this
   evidence (read-only roles check the records only). A stale export, or
   any missing or mismatched revision record, expected-table source, freeze
   record or hash, makes the decision `BLOCKED`. The decision covers those
   inputs only.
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
