---
name: freecad-automation
description: "Automate FreeCAD enclosure and mounting-part operations with verified scripts, imports and reopen checks. 日本語: FreeCAD操作、筐体CAD、STEP読込、寸法確認。"
compatibility: FreeCAD 1.x Python interface; verify actual application/console version and API availability each session. Existing MCP access is optional and separately tested.
metadata:
  discipline: enclosure
  phase: design
  kind: tool
---

# FreeCAD automation

1. Discover the actual FreeCAD executable, Python console/API and version.
   Do not infer availability from an installed Python package or old session.
2. Start with an authorized test document. Verify document creation, named
   objects, recompute, save, reopen and export separately.
3. Use explicit mm units, coordinates and parameterized dimensions for
   board enclosures/brackets. Preserve native document references.
4. Inspect solid validity, bounding boxes, volumes, mount placement and
   relevant intersections numerically. Recompute before reading shapes.
5. Save the native document and export required STEP/mesh files with confirmed
   APIs. Reopen and remeasure them; do not claim persistence from save alone.
6. Only if the host explicitly grants the operation and the MCP is connected,
   inspect its schema and verify a bounded operation. Connection alone is
   not permission. A documented API is not an exposed MCP capability. Do not install
   a new server or silently change application preferences to overcome a blocker.

Return operation/version/results, native/export hashes and numerical checks.
Do not substitute FreeCAD output for a separately requested native animation
deliverable from another CAD application.

References: [FreeCAD scripting](https://wiki.freecad.org/FreeCAD_Scripting_Basics),
[FreeCAD source](https://github.com/FreeCAD/FreeCAD).
