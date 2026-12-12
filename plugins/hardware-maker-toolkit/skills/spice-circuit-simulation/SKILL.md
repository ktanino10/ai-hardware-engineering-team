---
name: spice-circuit-simulation
description: Simulate circuits using a verified KiCad/ngspice path with sourced models and explicit analysis conditions. Use for SPICE解析、回路シミュレーション、過渡解析、動作点確認.
compatibility: KiCad 10 simulator or standalone ngspice with its actual reported version; verify model dialect and available batch/GUI execution separately.
metadata:
  discipline: simulation
  phase: verification
  kind: tool
---

# SPICE circuit simulation

1. Record circuit revision, model URL/revision/license, pin order and supported
   SPICE dialect. Manufacturer model presence does not establish accuracy
   outside its documented operating range. Do not redistribute restricted models.
2. Verify the actual ngspice runtime or KiCad simulator. A KiCad CLI executable
   alone is not evidence of a callable simulator API or GUI automation.
3. Define analysis type (operating point, DC, AC or transient), sources,
   load, temperature, initial conditions and solver settings.
4. Start with a synthetic resistor divider or RC response with an analytical
   expected result. Run the verified batch path, or record manual GUI execution
   as unperformed if it cannot be operated.
5. Check convergence, warnings, finite results, units, sample times and
   expected-versus-actual values using predefined tolerances.
6. Separate numerical predictions, model assumptions and measured hardware
   results. Never tune the model silently to match an intended conclusion.

Return netlist/model provenance, command/version, conditions, result hashes,
analytical comparisons and limitations. Circuit simulation does not replace
independent circuit review, thermal qualification or fabrication approval.

References: [KiCad schematic simulator](https://docs.kicad.org/10.0/en/eeschema/eeschema.html#simulator),
[ngspice manual](https://ngspice.sourceforge.io/docs.html).
