---
name: requirements-engineering
description: "Standard procedure for turning a rough, possibly ambiguous statement of intent into a measurable, prioritized (MoSCoW), contradiction-free requirements document, run before Component Selection. Use this whenever starting a new hardware design or when requirements are vague, incomplete, or conflicting. 日本語: 電子工作の要件整理。"
metadata:
  discipline: cross
  phase: requirements
  kind: workflow
---

# Skill: Requirements Engineering

## Purpose

Turn a rough, possibly ambiguous statement of intent into a requirements
document that Component Selection can actually act on. This runs **before**
Component Selection (`docs/workflow.md` Phase 1).

## When to use

At the start of a design cycle, or whenever requirements change materially
(new subsystem, changed constraint, changed target environment).

## Inputs

- Whatever the human Product Owner has said, in any form (a sentence, a
  bullet list, a half-finished spec).
- Prior `requirements/requirements.md`, if updating rather than starting
  fresh.

## Procedure

1. **Detect ambiguity.** Flag statements that can't be tested/verified as
   written (e.g. "low power", "fast enough", "small"). List each as an open
   question.
2. **Quantify.** For each flagged item, propose a measurable, testable
   version with units and tolerance (e.g. "low power" → "average current
   draw ≤ 50 mA at 3.3 V over a 1-minute duty cycle"). Confirm the proposed
   number with the human — do not silently invent a number and treat it as
   settled.
3. **Prioritize.** Classify each requirement (e.g. Must / Should / Could /
   Won't, or Critical / Important / Nice-to-have). Priority affects trade-off
   decisions later (Component Selection, Conflict Resolution).
4. **Detect conflicts and gaps.** Check for:
   - Requirements that contradict each other (e.g. a cost ceiling
     incompatible with a stated performance floor)
   - Missing categories: electrical (voltage rails, current budget,
     interfaces), environmental (temperature range, vibration if
     applicable), mechanical/form factor, safety/regulatory,
     non-functional (cost target, schedule)
   - For a PCB and enclosure, apply the
     [ecad-mcad-exchange](../../../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md)
     starting-point table now, without requiring CAD files. Capture what
     is binding, who can change it and the decision or comparison still
     needed. Pass proposed fields to Mechanical Lead via Hardware Lead for
     `hardware/mechanical-interface.md`. Link the requirements rather than
     maintaining a second set of dimensions. This is not layout authority.
5. **Write `requirements/requirements.md`** using its template. Every
   requirement gets a stable ID (e.g. `REQ-001`) so
   `requirements/traceability-matrix.md` can reference it later.
6. **Prepare traceability rows** with one per requirement, `Status = Pending`.
   Only Hardware Lead reserves serial publication of
   `requirements/traceability-matrix.md` under `docs/work-execution.md`.
7. **Get human sign-off.** Requirements sign-off is not parallel-safe and is
   a HITL checkpoint in spirit (it seeds every downstream architecture/
   component decision) — confirm with the human before treating requirements
   as final.

## Output

`requirements/requirements.md` (filled in), proposed traceability rows,
and an explicit list of remaining open questions. The phase handoff
requires Hardware Lead's committed matrix.

## Common failure modes to avoid

- Quietly resolving an ambiguous requirement without flagging that you did
  so — the human should see and confirm the quantification, not discover it
  three phases later baked into a component choice.
- Treating "requirements engineering" as a one-time step — re-run it (at
  least the quantify/conflict-check parts) whenever requirements change.
- Skipping environmental/mechanical/safety categories because the human only
  mentioned electrical function.

## Reusable tool procedures (ver2)

Read the needed canonical file directly; no manual plugin install is
required in this repository. These procedures do not replace the gates above.

- [board-bringup-test](../../../plugins/hardware-maker-toolkit/skills/board-bringup-test/SKILL.md)
