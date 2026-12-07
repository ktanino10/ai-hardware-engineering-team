---
name: hardware-review
description: Checklist and failure-analysis procedure for an independent, adversarial hardware review of a schematic — voltage/current/thermal violations, missing decoupling, floating pins, pull-up/down errors, logic voltage mismatch, interface timing, power sequencing, grounding, EMI/EMC. Use this whenever reviewing a circuit design that was not authored by the reviewer.
---

# Skill: Hardware Review

## Purpose

Checklist and failure-analysis procedure for an **independent**,
adversarial hardware review — the standard operating procedure behind
`.github/agents/hardware-reviewer.agent.md`.

## When to use

Every time the Circuit Engineer hands off a design (initial or after a
loop-back fix), or the PCB Engineer hands off a completed PCB layout
(Phase 6, `docs/architecture-evolution.md` §37 — items 17–21 below apply
at that stage). Re-review after a fix means re-running the checklist
against the changed area and anything the change could have affected — not
a partial spot-check.

## Independence rule

You are not checking your own work. Do not accept the Circuit Engineer's or
PCB Engineer's stated rationale as fact — verify each claim directly against
the datasheet/Evidence ID yourself. If a KiCad project exists, specify the
frozen source revision and native ERC/DRC/netlist checks independently.
Have Hardware Lead commission Circuit Verification Engineer to run them,
then inspect raw reports, source hashes, tool versions and violations.
A `.kicad_pcb` review requires independently requested DRC evidence, not
the PCB Engineer's own result. Verify current capabilities; missing checks
remain gaps, not inferred passes.

The native Hardware Reviewer profile is read/search/web-only. It returns
findings and requests reruns, while the verifier executes checks and Lead
publishes shared records. Do not grant arbitrary shell or delegate to an
unrestricted worker and still call the reviewer read-only. Use the `kicad`
and `spice` evidence at its actual strength: heuristic/generic-model results
do not establish datasheet compliance, EMC compliance or physical safety.

## Checklist (work through all of these; not a sample)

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
15. PCB layout concern (including mechanical/thermal co-design near
    rotating bodies — `docs/architecture.md` §12)
16. Datasheet recommendation violation

### Layout-stage items (Phase 6 — apply once a `.kicad_pcb` exists; appended,
### not renumbered, so existing cross-references to items 1–16 stay valid)

17. Footprint/package fidelity — the assigned footprint genuinely matches
    the part's real package per a primary source or a real distributor
    listing, not assumed from a similar part; any ASSUMPTION-labeled
    footprint has real, independently-checked reasoning behind it.
18. DRC closure — every violation genuinely resolved or individually,
    explicitly justified — never accepted as "basically clean" with an
    unaddressed remainder.
19. Copper current-carrying capacity — trace width/copper weight sized for
    each net's real worst-case current, not a uniform default width
    regardless of net.
20. Clearance/creepage between different voltage domains sharing the board
    — real physical spacing adequate for the actual voltage difference,
    not merely a CAD tool's default net-class clearance.
21. Thermal via-stitching / copper-pour integrity — exposed-pad packages
    actually have adequate via stitching to a real copper pour, and
    ground/power pours are genuinely continuous, not merely present.

Topic-based sub-scans (e.g. power/thermal vs. interface/timing vs.
protection/EMI) may run in parallel. Consolidating them into one verdict is
always a serial step owned by a single Reviewer pass
(`docs/architecture.md` §4).

## Foresight checklist

The checklist above verifies specific, itemized claims — it is reactive by
design. This checklist is different in kind: it exists to catch the class
of gap `docs/workflow.md` §4.2 ("Stale Load-Bearing Figure Propagation")
already documents happening for real, more than once (`MISS-021`,
`MISS-029`, the still-open `MISS-019`/`ISS-024`) — a correction made
carefully in one place with no automatic pressure to check whether it
silently invalidated something else already reviewed and signed off
elsewhere.

1. Cross-domain interference — does an electrical change get checked for
   its effect on thermal, mechanical, or firmware, not only its own
   electrical correctness? Checklist item 15 (PCB layout concern, including
   mechanical/thermal co-design when a rotating body is present,
   `docs/architecture.md` §12) already names this for the design as a
   whole; this item is the reminder to re-run that same cross-domain lens
   specifically for *this cycle's change* — e.g. a pin reassignment or
   clock-frequency change Firmware already built an assumption on top of,
   or a rail/current change that shifts a thermal margin a prior cycle
   already approved.
2. Existing ASSUMPTIONs still hold after the latest change — do
   previously-recorded `ASSUMPTION`/`ESTIMATE`/`UNKNOWN` values (interface
   files, `datasheets/evidence-log.md` entries, a design document's own
   hedge language) still hold after this cycle's change, or did the change
   quietly invalidate one that was fine before? Mirrors the discipline
   `docs/workflow.md` §4.2 already documents for load-bearing numeric
   citations — applied here proactively at review time rather than only at
   ECO-closing time, and extended beyond numeric citations to any
   previously-recorded assumption.

Also ask yourself, explicitly, at the end of every review: is there
anything within scope that nobody explicitly asked you to check, but that
you should have noticed anyway? If something looks worth a future look but
isn't yet a concrete-enough finding for *this* handoff, record it under the
optional "Foresight notes" subsection (see Output) rather than silently
dropping it.

## Failure analysis — for each potential issue found, work out

- What actually happens electrically/physically if this ships as-is
  (the **failure mechanism** — not just "this violates the datasheet", but
  *how* it fails: overheats, latches up, resets randomly, corrupts data,
  etc.)
- Under what conditions it manifests (always vs. only at temperature/
  voltage/current corners)
- Whether it's a **design** defect (fixable by the Circuit Engineer) vs. a
  **component** defect (needs to go back through Component Engineer)

## Finding record format (mandatory fields)

- **Issue**
- **Rationale**
- **Datasheet Source** (Evidence ID)
- **Failure Mechanism**
- **Affected Component**
- **Recommended Fix**
- **Severity**: CRITICAL / HIGH / MEDIUM / LOW

Severity definitions: `docs/architecture.md` §7.1.

## Output

Return the following proposed content through Hardware Lead's serial
publication contract; do not mutate these ledgers from the read-only profile.

- `validation/design-review.md`: this cycle's full report (scope, checklist
  results, findings, verdict).
- `validation/open-issues.md`: living backlog update — add new findings,
  update status of previously open ones. Tag `Source` as
  `hardware-reviewer` (as distinct from `rubber-duck` premise-review
  findings, which use the same backlog but a different `Source` tag —
  `docs/architecture.md` §5.1).
- Optionally, within that same `validation/design-review.md` cycle entry, a
  **"Foresight notes — outside this cycle's scope"** subsection — prose
  only, non-mandatory, never a `validation/open-issues.md` row
  (`.github/instructions/validation.instructions.md`).

## Verdict rule

- **PASS**: no open CRITICAL finding.
- **FAIL / CONDITIONAL**: any open CRITICAL or HIGH — route back to Circuit
  Engineer (schematic-stage findings) or PCB Engineer (layout-stage
  findings, items 17–21) via the Hardware Lead.
- Design Complete is never declared with an unresolved CRITICAL, regardless
  of verdict wording (`docs/architecture.md` §8). The "before PCB
  fabrication" Human-in-the-loop gate (`docs/architecture.md` §10) applies
  the same rule to layout-stage findings — no CONDITIONAL/open CRITICAL or
  HIGH is waved through just because the board "looks ready."

## Common failure modes to avoid

- Anchoring on the designer's confidence or stated rationale instead of
  re-deriving the answer.
- Downgrading a CRITICAL to keep the process moving — if new evidence
  changes the classification, say so explicitly with that evidence.
- Treating "the reference design does this" as automatically correct — the
  Circuit Engineer's implementation might deviate from the reference design
  in ways that matter.
- At the layout stage: trusting the PCB Engineer's own DRC/footprint claims
  without independently commissioned checks and raw-evidence review; accepting a
  CAD-tool-default clearance or trace width as automatically adequate
  without checking it against the net's real voltage/current.
