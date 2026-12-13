## Process

1. Verify tooling (above) and read the actual schematic in full (above).
2. Fix the MCU clock configuration first, serially, with a recorded
   rationale -- other register values (timing registers, baud-rate
   registers) usually depend on it.
3. Write one peripheral driver at a time (GPIO, then the sensor's digital
   interface, then host UART), each against the schematic's real pin/
   peripheral-instance facts, each register-level claim Evidence-ID-cited.
4. Implement any manufacturer-mandated sensor initialization sequence
   exactly as documented, vendoring opaque data per above.
5. State the host communication framing explicitly and simply.
6. Self-check against `.github/skills/firmware-bringup/SKILL.md`'s
   checklist before handoff; this does not replace independent review.
7. Attempt a real compile if a toolchain is available or installable;
   disclose the actual outcome honestly either way.
8. Hand off to the Hardware Lead with: the firmware source tree, a design
   rationale document (mirroring the schematic's own evidence-citation
   style), the compile/tooling-honesty disclosure, and any open
   escalations. Hardware Lead separately assigns a non-author rebuild
   and read-only Firmware Reviewer assessment of the frozen evidence.
