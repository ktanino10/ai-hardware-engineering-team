---
name: pcb-routing-guidelines
description: Plan PCB placement and routing from verified stack-up, current, return-path and manufacturing constraints. Use for 基板配線、部品配置、電源配線、グランド設計.
metadata:
  discipline: electrical
  phase: design
  kind: guide
---

# PCB routing guidelines

## Inputs

Use the approved connectivity, stack-up, board envelope, connector and mounting
locations, signal requirements, operating currents and fabricator design rules.
Missing values remain unknown; never invent universal widths or clearances.

## Procedure

1. Place mechanically constrained components first, then sensitive circuits,
   power conversion and decoupling based on manufacturer application guidance.
2. Plan each current loop and its return path. Check reference-plane continuity,
   crossings, switching loops, analog/digital coupling and connector protection.
3. Derive widths, spacings and via requirements from the actual stack-up, current,
   temperature allowance and manufacturing process, recording the method.
4. Route by constraint priority; inspect return paths after every plane change.
   Verify decoupling placement and current path, not just logical connectivity.
5. For scripted or automated placement/routing, take its parameters from the
   board's actual rule set and record that source; tool defaults are not rules.
   After every batch or replay, inspect the change set for duplicated objects
   (for example a second board outline) and edits outside the assigned scope.
6. Check clearances, courtyard/height, holes, accessible connectors and enclosure
   interfaces against the frozen mechanical inputs.
7. Run actual DRC and independent review before treating the layout as verified.
   Unrouted nets, exclusions and unverified assumptions stay visible.

Output a constraint-to-layout checklist, rationale and unresolved decisions.
Routing completion is neither fabrication authorization nor physical qualification.

Reference: [KiCad PCB editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html).
