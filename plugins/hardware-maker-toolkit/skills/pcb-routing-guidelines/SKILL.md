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

Use [ECAD-MCAD exchange](../ecad-mcad-exchange/SKILL.md) for initial
interface planning. Placement and routing consume the resulting interface
record; they do not select a starting route or redefine fixed dimensions.
Respect keep-outs and use the approved connectivity, stack-up, board envelope,
connector and mounting locations, signal requirements, operating currents
and fabricator design rules. Return conflicts to the owners before routing.
Missing values remain unknown; never invent universal widths or clearances.

## Procedure

1. Before any placement or routing, manual or automated, confirm each rule
   and tool parameter against the approved design constraints and the
   fabricator's rules and record that source. Tool defaults, or board
   settings the same tool wrote, do not justify themselves; unconfirmed
   values stay unknown for the owner.
2. Place mechanically constrained components first, then sensitive circuits,
   power conversion and decoupling based on manufacturer application guidance.
3. Plan each current loop and its return path. Check reference-plane continuity,
   crossings, switching loops, analog/digital coupling and connector protection.
4. Derive widths, spacings and via requirements from the actual stack-up, current,
   temperature allowance and manufacturing process, recording the method.
5. Route by constraint priority; inspect return paths after every plane change.
   Verify decoupling placement and current path, not just logical connectivity.
6. After every scripted or automated batch or replay, check both the file change set (including new
   files and out-of-scope edits) and the actual objects against the baseline,
   for example an unintended second board outline; tools that regenerate
   identifiers make a text diff alone insufficient.
7. Check clearances, courtyard/height, holes, accessible connectors and enclosure
   interfaces against the frozen mechanical inputs.
8. Run actual DRC and independent review before treating the layout as verified.
   Unrouted nets, exclusions and unverified assumptions stay visible.

Output a constraint-to-layout checklist, rationale and unresolved decisions.
Routing completion is neither fabrication authorization nor physical qualification.

Reference: [KiCad PCB editor](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html).
