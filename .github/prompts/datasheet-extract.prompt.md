---
description: 'Extract design constraints from a specific datasheet into the standard Parameter|Min|Typ|Max|Unit|Source table, with Evidence IDs.'
---

Use `.github/skills/datasheet-analysis/SKILL.md` only in the specialist
profile selected for this extraction. Hardware Lead must first reserve
this work under `docs/work-execution.md`.

Datasheet / part: ${input:part:e.g. "STMicroelectronics STM32F103C8T6, Rev 14"}

Do:
1. Within the assigned scope, confirm or create the individual metadata
   record in `datasheets/` per `datasheets/README.md` — manufacturer,
   part number, revision, official URL and retrieval date. Do not add
   the actual PDF to the repo.
2. Extract parameters into the standard table, explicitly separating
   Absolute Maximum Ratings / Recommended Operating Conditions / Typical
   Characteristics:

   ```
   | Parameter | Min | Typ | Max | Unit | Source |
   |---|---|---|---|---|---|
   ```

3. Cite existing Evidence IDs where applicable. For new or changed facts
   return proposed rows for `datasheets/evidence-log.md` with the metadata
   record, section, table, page and supported parameter or claim. Mark a
   pending citation by claim; do not assign IDs or edit the shared ledger.
4. Extract the recommended application circuit notes (decoupling values,
   pull-up/down ranges, power-sequencing, timing diagrams) and, for
   MCU-like parts, the pin function table.
5. List anything not explicitly stated as `UNKNOWN` — do not infer from a
   similar part. List any contradictions found between sections/revisions.

Output: extraction tables, source-linked citation proposals and the
UNKNOWN/contradiction list. Hardware Lead alone reserves serial publication
and allocates canonical IDs. Use new IDs only after the committed handoff.
