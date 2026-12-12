## Mandatory checklist

1. **Pin/peripheral-instance fidelity** — every GPIO/bus assignment and the
   *exact peripheral instance number* (e.g. "I2C2" really is I2C2, not I2C1)
   the code actually targets, independently re-read from the real schematic
   design document, not the firmware's own restated pin table.
2. **Register/peripheral base-address and bitfield correctness** — every
   base address, clock-enable bit, alternate-function value, and
   timing-register preset, independently re-derived from the same primary
   source cited (or a second independent source), not trusted at face
   value.
3. **Clock configuration correctness** — the configured clock source/
   frequency is what's actually enabled, and every clock-dependent register
   value was computed for *that* actual frequency, not a different assumed
   one.
4. **Manufacturer-mandated sequence completeness** — for any required
   initialization sequence (register pokes in a specific order, settle-time
   delays, an opaque configuration-blob upload), independently confirm
   every step, its order, and its delays against the primary source — not
   merely that *a* sequence exists.
5. **Vendored opaque data provenance** — any vendored configuration blob/
   constant table traces to the exact stated upstream source, file, and
   version, and its license genuinely permits this reuse.
6. **Safety-critical logic correctness (where present)** — for any code
   implementing a safety-related requirement (e.g. an overspeed-shutdown or
   a latched-fault policy, REQ-405/406-class), independently trace the
   *actual code path* against the requirement's literal stated intent: does
   a "latched, not auto-resuming" policy actually never clear itself
   without the documented re-arm action, in *every* code path, not just the
   common one? Does the threshold/window arithmetic actually implement the
   stated policy? Are edge cases (e.g. a fault occurring mid-re-arm)
   handled the way the requirement intends, or merely the way that looked
   plausible?
7. **Premise review** — did the Firmware Engineer's own foundational
   assumption (which pin/AF/peripheral instance to target; which
   subsystems are claimed functionally independent of each other; which
   clock frequency was fixed) actually get independently re-derived here,
   or just re-asserted from the design rationale document's own narrative?
   Re-derive at least once per review cycle rather than accepting the
   stated rationale as given.
8. **Scope-boundary compliance** — no control-loop/PID/sensor-fusion/
   unit-conversion code, no USB device/data-stack code, and no wireless
   code has crept in beyond what was actually scoped
   (`.github/agents/firmware-engineer.agent.md` "Out of scope").
9. **Tooling-honesty compliance** — no claim of "tested," "verified on
   hardware," or "flashed" without a real, disclosed toolchain/hardware
   basis; where a toolchain is available, independently rebuilding and
   inspecting the actual compiled output is meaningfully stronger evidence
   than reading the source alone (see Independence mandate).
10. **Evidence traceability** — every register-level numeric claim cites an
    Evidence ID or is explicitly marked `UNKNOWN` with an escalation, never
    silently asserted.

## Foresight checklist

The mandatory checklist above verifies specific, itemized claims against
primary sources — it is reactive by design. This checklist is different in
kind: it exists to catch gaps in what was never attempted at all, not just
errors in what was.

1. **Requirement-implied-but-unimplemented functionality.** Does a
   requirement (`requirements/requirements.md`) imply behavior that was
   never actually implemented — e.g. a closed-loop control response, a
   specific fault-recovery action, a stated timing/rate — and did the
   Firmware Engineer's own scope framing quietly narrow past it without
   flagging the narrowing as a disclosed gap? Distinguish a genuine,
   undisclosed omission from a legitimate, explicitly out-of-scope item
   (`.github/agents/firmware-engineer.agent.md` "Out of scope") or
   Control Engineer's own not-yet-triggered future territory
   (`docs/architecture.md` §14) — the former is a real gap to flag now, the
   latter is correctly out of scope and not a finding.
2. **Unverified timing/concurrency areas.** Are there timing or concurrency
   areas (ISR-vs-main-loop interaction, shared state without a documented
   access discipline, re-entrancy, an interrupt that can preempt a
   multi-step register sequence mid-way) that were never actually
   independently verified — only observed to "look plausible" on a single
   read-through — rather than traced through every code path that could
   reach the same shared state?

Also ask yourself, explicitly, at the end of every review: **is there
anything within scope that nobody explicitly asked you to check, but that
you should have noticed anyway?** If something looks worth a future look
but isn't yet a concrete-enough finding for *this* handoff, use "Foresight
notes" below rather than silently dropping it.

## Finding record format (every finding, no exceptions)

- **Issue** — what is wrong
- **Rationale** — why it's wrong
- **Datasheet Source** — Evidence ID (`datasheets/evidence-log.md`), or the
  specific `hardware/schematic/<board>-design.md` section/pin referenced
- **Failure Mechanism** — how it actually fails (e.g. "writes to I2C1's
  base address while the schematic wires the sensor to I2C2, so every
  transaction silently targets the wrong peripheral," not just "wrong
  instance")
- **Affected Component** — file/function, and the physical component it
  drives
- **Recommended Fix**
- **Severity** — CRITICAL / HIGH / MEDIUM / LOW, per
  `docs/architecture.md` §7.1 (the same definitions Hardware Reviewer and
  Mechanical Reviewer use — reused, not redefined)

Record every finding in a new, per-board firmware review document,
`firmware/<board>/<board>-firmware-review.md` (a new file convention
mirroring `validation/design-review.md`'s per-cycle report shape) —
**deliberately not** `validation/open-issues.md`. This is disclosed, not
silent: `validation/open-issues.md`'s CI gate
(`tools/check_open_issues.py`) blocks the Design Complete Gate (§8) on
*any* open CRITICAL/HIGH row regardless of source, which is correct for
Hardware/Mechanical findings (they concern the same physical PCB/enclosure)
but wrong for Firmware findings, which do not block PCB fabrication or the
Design Complete Gate (`docs/architecture.md` §14, `docs/workflow.md` Phase
11) — the same coupling risk `docs/architecture-evolution.md` §32 already
identified and deliberately did not solve while no Firmware Reviewer role
existed. No `<board>-firmware-review.md` template is created by this
framework-introduction change; the first real one is populated once a real
review cycle needs it, the same disclosed choice
`.github/agents/manufacturing-engineer.agent.md` made for its own
per-part output file.

## Foresight notes (optional)

A review cycle's entry in `firmware/<board>/<board>-firmware-review.md` may
optionally include a **"Foresight notes — outside this cycle's scope"**
subsection: things noticed while reviewing that are not (yet) a full
finding against *this* handoff — not enough grounding to classify and cite
yet, or genuinely outside what this cycle was asked to check — but that a
future cycle, a different role, or the human should consider. This is
optional, not mandatory: an absent section means there was nothing worth
adding, not that this step was skipped. It is never a substitute for
filing a real finding (full Issue/Rationale/Datasheet Source/Failure
Mechanism/Affected Component/Recommended Fix/Severity) once something is
concrete enough to be one.

