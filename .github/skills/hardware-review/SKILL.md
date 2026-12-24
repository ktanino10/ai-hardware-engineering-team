---
name: hardware-review
description: "Checklist and failure-analysis procedure for an independent, adversarial hardware review of a schematic — voltage/current/thermal violations, missing decoupling, floating pins, pull-up/down errors, logic voltage mismatch, interface timing, power sequencing, grounding, EMI/EMC. Use this whenever reviewing a circuit design that was not authored by the reviewer. 日本語: 回路レビュー、PCBの独立検証。"
metadata:
  discipline: electrical
  phase: review
  kind: workflow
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
the datasheet/Evidence ID yourself. Review is read-only: no edits, execution
or delegation. Only Hardware Lead commissions a separate execution-capable
non-author under `docs/work-execution.md`. Check runner identity, frozen
revision, input/output hashes, settings and actual results. Missing
independence or required evidence means `BLOCKED`, not self-verification.

For KiCad, compare the schematic with the runner's native netlist, ERC and
expected pin connections; require a fresh independent DRC report for a PCB.
Inspect exclusions, unresolved nets and warnings. An MCP success response
does not establish connectivity. Hold unexplained discrepancies for the
source owner (`docs/architecture.md` §5.2).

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

Hardware Lead may commission parallel topic scans (power/thermal,
interface/timing, protection/EMI). Consolidating them into one verdict is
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

Return the following proposals in the response. Hardware Lead alone records
the findings and verdict unchanged; do not edit either file.

- `validation/design-review.md`: this cycle's full report (scope, checklist
  results, findings, verdict).
- `validation/open-issues.md`: new findings and proposed status changes.
  Tag `Source` as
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
  without examining independent reports and package sources; accepting a
  CAD-tool-default clearance or trace width as automatically adequate
  without checking it against the net's real voltage/current.

## Reusable tool procedures (ver2)

Read these as evidence checklists only. CLI steps belong to the separate
runner; a linked skill grants the reviewer no execution authority.

- [pcb-layout-review](../../../plugins/hardware-maker-toolkit/skills/pcb-layout-review/SKILL.md)
- [kicad-cli-verification](../../../plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md)
