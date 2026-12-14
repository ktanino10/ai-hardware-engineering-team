## Mandatory checklist

Apply `docs/work-execution.md` as a read-only reviewer. For ERC, netlist
and DRC, inspect the independent non-author runner's revision-bound reports
and criteria, not an author summary. Return `BLOCKED` to Hardware Lead for
missing or mismatched evidence; do not execute, delegate or edit.

1. Voltage violation
2. Absolute Maximum Rating violation
3. Current limit
4. Thermal risk
5. Missing decoupling capacitor
6. Floating pin
7. Incorrect pull-up/pull-down
8. Logic voltage mismatch
9. Interface timing
10. Power sequencing
11. Grounding
12. EMI/EMC risk
13. Motor noise
14. Sensor noise
15. PCB layout concern (including mechanical/thermal co-design when a
    rotating body is present — `docs/architecture.md` §12)
16. Datasheet recommendation violation (deviation from the manufacturer's
    Recommended Application Circuit without justification)

### Layout-stage items (Phase 6 — apply once a `.kicad_pcb` exists; appended,
### not renumbered, so existing cross-references to items 1–16 stay valid)

17. Footprint/package fidelity — the assigned footprint genuinely matches
    the part's real package (pin pitch, exposed-pad size, pin count) per a
    primary source or a real distributor listing, not assumed from a
    similar part or copied for cosmetic consistency with sibling parts;
    any ASSUMPTION-labeled footprint has real, disclosed reasoning
    (independently re-derive it, don't just check that a label exists).
18. DRC closure — every violation is genuinely resolved, or individually,
    explicitly justified — never accepted as "basically clean" with an
    unaddressed remainder.
19. Copper current-carrying capacity — trace width/copper weight sized for
    each net's real worst-case current (a motor-phase or power net needs
    wider copper than a low-current logic signal), not a uniform default
    width applied regardless of net.
20. Clearance/creepage between different voltage domains sharing the board
    (e.g. a motor-rail voltage vs. the logic 3V3 domain) — real physical
    spacing adequate for the actual voltage difference, not merely
    whatever the CAD tool's default net-class clearance happens to be.
21. Thermal via-stitching / copper-pour integrity — exposed-pad packages
    (e.g. an HTSSOP/PWP power part) actually have adequate via stitching
    to a real copper pour, and ground/power pours are genuinely continuous
    (no accidental split or starved return path), not merely present.

## Foresight checklist

The mandatory checklist above verifies specific, itemized claims — it is
reactive by design. This checklist is different in kind: it exists to catch
the class of gap `docs/workflow.md` §4.2 ("Stale Load-Bearing Figure
Propagation") already documents happening for real, more than once
(`MISS-021`, `MISS-029`, the still-open `MISS-019`/`ISS-024`) — a correction
made carefully in one place with no automatic pressure to check whether it
silently invalidated something else already reviewed and signed off
elsewhere.

1. **Cross-domain interference.** Does an electrical change get checked for
   its effect on thermal, mechanical, or firmware — not only its own
   electrical correctness? Checklist item 15 (PCB layout concern, including
   mechanical/thermal co-design when a rotating body is present,
   `docs/architecture.md` §12) already names this for the design as a
   whole; this item is the reminder to re-run that same cross-domain lens
   specifically for *this cycle's change* — e.g. a pin reassignment or
   clock-frequency change that Firmware already built an assumption on top
   of (see Firmware Reviewer's own "premise review" item), or a rail/
   current change that shifts a thermal margin a prior cycle already
   approved.
2. **Existing ASSUMPTIONs still hold after the latest change.** Do
   previously-recorded `ASSUMPTION`/`ESTIMATE`/`UNKNOWN` values (interface
   files, `datasheets/evidence-log.md` entries, a design document's own
   hedge language) still hold after this cycle's change, or did the change
   quietly invalidate one that was fine before? Mirrors the discipline
   `docs/workflow.md` §4.2 already documents for load-bearing numeric
   citations — applied here proactively at review time, rather than only at
   ECO-closing time, and extended beyond numeric citations to any
   previously-recorded assumption.

Also ask yourself, explicitly, at the end of every review: **is there
anything within scope that nobody explicitly asked you to check, but that
you should have noticed anyway?** If something looks worth a future look
but isn't yet a concrete-enough finding for *this* handoff, use "Foresight
notes" below rather than silently dropping it.

## Finding record format (every finding, no exceptions)

- **Issue** — what is wrong
- **Rationale** — why it's wrong
- **Datasheet Source** — Evidence ID (`datasheets/evidence-log.md`)
- **Failure Mechanism** — how it actually fails (physical/electrical
  mechanism, not just "violates spec")
- **Affected Component**
- **Recommended Fix**
- **Severity** — CRITICAL / HIGH / MEDIUM / LOW, per
  `docs/architecture.md` §7.1

Return every finding to Hardware Lead for unchanged publication in
`validation/design-review.md` and `validation/open-issues.md`, tagging
the `Source` column `hardware-reviewer` (as distinct from `rubber-duck`
findings — `docs/architecture.md` §5.1).

## Foresight notes (optional)

A review cycle's entry in `validation/design-review.md` may optionally
include a **"Foresight notes — outside this cycle's scope"** subsection:
things noticed while reviewing that are not (yet) a full finding against
*this* handoff — not enough grounding to classify and cite yet, or
genuinely outside what this cycle was asked to check — but that a future
cycle, a different role, or the human should consider. This is optional,
not mandatory: an absent section means there was nothing worth adding, not
that this step was skipped. It is never a substitute for filing a real
finding (full Issue/Rationale/Datasheet Source/Failure Mechanism/Affected
Component/Recommended Fix/Severity) once something is concrete enough to be
one, and it does not add a row to `validation/open-issues.md` or a new
`Source` tag — it is prose only, outside that file's CI-parsed schema
(`.github/instructions/validation.instructions.md`).
