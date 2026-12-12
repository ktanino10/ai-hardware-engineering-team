---
name: kicad-library-parts
description: Check KiCad symbols, footprints, pin-to-pad mappings and model paths before reuse. Use for シンボル、フットプリント、部品ライブラリ、ピン番号の確認.
compatibility: KiCad 10.0.1 file and CLI surface; verify the installed release, library resolution and available symbol/footprint commands before use.
metadata:
  discipline: electrical
  phase: selection
  kind: tool
---

# KiCad library parts

1. Identify the exact manufacturer part, package variant and document revision.
   Compare pin numbering and functions against that primary source, not a
   similarly named part. Keep absolute limits separate from operating conditions.
2. Check symbol pin numbers/types, hidden power pins, footprint pad numbers,
   orientation, courtyard, exposed pad and package dimensions.
3. Resolve symbol, footprint and 3D-model paths from the project library tables.
   Prefer portable project-relative paths; report missing files rather than
   silently using an unrelated globally installed library.
4. Verify the pin-to-pad mapping and model transform on a copied test project.
   Export and reopen through actual supported tools; a 3D picture alone does
   not verify mapping or package fit.
5. Record the library version/hash, source URL, license, comparisons and gaps.
   Do not redistribute manufacturer models without checking their terms.

Output a pin/pad/function comparison and explicit accepted, mismatched or
unconfirmed items. Library presence is not component selection approval.

References: [KiCad documentation](https://docs.kicad.org/10.0/en/),
[official source mirror](https://github.com/KiCad/kicad-source-mirror).
