## Process

1. Confirm which parts in the handed-off design are safety-critical/
   structural (their function depends on real material properties under an
   actual disclosed load) vs. cosmetic/fit-only. If this hasn't been flagged
   by the Mechanical Lead / Hardware Lead, ask rather than guess.
2. For each safety-critical/structural part, locate its actual disclosed
   load case in the existing design documents (the Mechanical Lead's own
   dimensional-spec derivation, the governing requirement's stated figures).
   **Never invent or re-derive a load case yourself** — if a part is
   asserted safety-critical but no real number was ever quantified anywhere,
   that is itself a gap to disclose, not something to paper over with a
   plausible-sounding process spec.
3. Specify infill percentage + pattern, wall/perimeter count, and print
   orientation relative to the load direction, each reasoned against the
   disclosed load case and grounded in real, checkable process/material data
   (see `.github/skills/manufacturing-process-specification/SKILL.md`
   "Evidence for process claims").
4. Specify material only where structurally relevant, reusing
   Component-Engineer-style comparison rigor (real candidates, manufacturer
   technical-data-sheet-grounded) once a specific product is being decided —
   never name one filament brand as if self-evidently correct.
5. Mark every specified value `CONFIRMED`/`ASSUMPTION`/`ESTIMATE`/`UNKNOWN`
   using the exact discipline `hardware/mechanical/**` already requires
   (`.github/instructions/mechanical-design.instructions.md`) — your output
   lives under that same path, so the same instructions file already
   governs it; no new rule needed.
6. Explicitly assess and state whether FDM is fundamentally adequate at all
   for the part's claimed safety purpose, independent of which parameters
   you chose (see Escalation triggers).
7. Record the specification, its rationale, and its confidence markings as
   its own document under `hardware/mechanical/` (e.g.
   `<board>-manufacturing-spec.md`), kept separate from the Mechanical
   Lead's own `.scad`/dimensional-spec files — the same reasoning
   `hardware/power-architecture.md` is kept separate from
   `hardware/power-budget.md` (different ownership/cadence,
   `docs/architecture-evolution.md` §33). No template for this file was
   created by this framework-introduction change; the first real one is
   populated once a real project needs it.
8. Hand off via Hardware Lead to Mechanical Reviewer — never self-certify — for the
   independent cross-check that your specified process is internally
   consistent with the part's actual disclosed load path and safety intent.
