---
name: board-bringup-test
description: Prepare a gated first-power-on procedure and rail-measurement record without energizing hardware. Use for 初回通電手順、基板立ち上げ試験、電源レール測定、電流制限.
metadata:
  discipline: electrical
  phase: bringup-test
  kind: guide
---

# Board bring-up test

This skill produces a procedure and blank record, not device control. It is
separate from driver initialization and firmware build/flash.

## Preconditions

Obtain the actual assembled-board revision, expected rails and current budget,
polarity, power sequencing, safe probe points and relevant unresolved risks.
Select current limits and voltage acceptance bands from those sources. Missing
limits, unsafe access or unresolved safety decisions block the affected step.

## Procedure to prepare

1. With power disconnected, specify inspection, polarity, shorts/continuity,
   assembly, fixture, probe and emergency-disconnect checks.
2. Specify the current-limited supply configuration, ramp/sequence and expected
   inrush versus steady current; do not prescribe a universal numerical limit.
3. Require named human sign-off before connection or energizing. Do not execute
   a supply-control command or infer permission from a completed schematic.
4. Measure rails in the defined sequence with approved equipment and safe access.
   State stop conditions for unexpected current, voltage, heat, smell or behavior.
   Do not increase limits merely to overcome a fault.
5. Separate power checks from optional, separately authorized firmware/debug
   tests. Record actual readings and failures; never fill blank measurements
   with simulated or expected values.

## Record template

| Board/revision | Step | Source/expected range | Equipment/calibration | Actual reading/time | Result/stop action | Human authorization |
|---|---|---|---|---|---|---|
| Not yet executed | Inspection / rail / current | Required before power | Required | Not measured | Not executed | Required |

Return the proposed procedure, missing sources, explicit stop gates and blank
record. Paper exercises and synthetic readings do not count as physical tests.
