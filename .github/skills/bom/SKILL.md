---
name: bom
description: Audit exact MPN, manufacturer, package, DNP and quantity fields in a KiCad BOM and export a scoped comparison. Use for an existing schematic's BOM completeness or consistency, not initial component approval, automatic sourcing, purchasing or order submission.
metadata:
  github-path: skills/bom
  github-pinned: 6b9767e19979cdef91631573753b1547efdbeab9
  github-ref: 6b9767e19979cdef91631573753b1547efdbeab9
  github-repo: https://github.com/aklofas/kicad-happy
  github-repo-id: "1176559390"
  github-tree-sha: 8e61d8ba5627abf4ebd36b8e244d91ffe434186d
---

# BOM consistency and export

`component-selection` still owns the source-grounded candidate comparison
and approval procedure. The approved selection record and exact schematic
revision must agree; symbol properties alone cannot override an approved part.

Use the pinned [upstream reference](UPSTREAM.md) for field/format details,
not its supplier orchestration, automatic write-back or ordering workflow.

1. Freeze the root schematic, hierarchical sheets, active variant and approved
   part record. Record hashes and any mismatch before making a proposal.
2. Run the read-only audit from the repository root:

   ```sh
   python3 .github/skills/bom/scripts/bom_manager.py analyze path/to/design.kicad_sch --json --recursive
   ```

3. Check MPN/manufacturer, exact package and pin mapping, reference designators,
   quantities, multi-unit parts, variant and DNP handling. Missing values are
   `UNKNOWN`, not an invitation to infer a purchasable equivalent.
4. Export only to a declared task output. Label prices/stock with source,
   currency, timestamp and quantity assumptions; absent live data is unknown.
   Distributor and fabrication skills are not installed.
5. Return proposed changes to Component/Circuit/PCB Engineer through Hardware
   Lead. `edit_properties.py` and `sync_datasheet_urls.py` are mutation tools:
   only the authorized source owner may apply them, after a dry-run and
   backup, never against unsaved live KiCad work. Recheck connectivity,
   affected evidence and downstream review validity afterward.

Generating an order-format file does not approve the BOM, fabrication,
assembly placement, a cart change or payment. Do not execute the upstream
ordering workflow, install supplier integrations or transmit private design
files to an external service.
See [the source lock](../kicad-happy.lock.json) and [license](../KICAD-HAPPY-LICENSE).
