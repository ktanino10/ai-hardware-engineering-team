---
name: datasheets
description: Extract and verify source-cited component constraints, pin functions and operating conditions from exact manufacturer documents. Use when a design or review needs datasheet evidence or a structured extraction cache; not for approving components or downloading entire supplier catalogs.
metadata:
  github-path: skills/datasheets
  github-pinned: 6b9767e19979cdef91631573753b1547efdbeab9
  github-ref: 6b9767e19979cdef91631573753b1547efdbeab9
  github-repo: https://github.com/aklofas/kicad-happy
  github-repo-id: "1176559390"
  github-tree-sha: b41d68671f6f16d72d27747b8909a147dcd5f42c
---

# Source-grounded datasheet extraction

Read [the project evidence procedure](references/project-evidence.md) first.
It preserves the former datasheet-analysis procedure, including Evidence IDs,
the Parameter/Min/Typ/Max/Unit/Source table and copyright boundaries.
It also applies to mechanical/component documents that do not need an
electronic extraction schema.

The pinned [upstream reference](UPSTREAM.md), scripts, schemas and prompts
provide optional machine-readable extraction, not a second source of truth.
The manufacturer document remains authoritative; an AI cache or its quality
score is not independent verification.

## Procedure

1. Identify the exact MPN, package, document revision, official URL, retrieval
   date and page/section. Keep the working PDF outside tracked source files,
   for example under ignored `datasheets/local-cache/`.
2. Apply the project evidence procedure. Separate Absolute Maximum Ratings,
   Recommended Operating Conditions and Typical Characteristics, including
   conditions and footnotes. Missing or contradictory facts stay `UNKNOWN`.
3. When an analyzer needs a cache, use the applicable upstream schema and
   explicit `--cache-dir` under the bounded task's ignored storage. Do not
   bulk-dispatch extraction tasks or create a new orchestrator automatically.
   Use real available PDF-reading tools; do not claim to read an image/PDF
   from text extraction alone when the needed diagram is missing.
4. The schema-validation/merge scripts need `jsonschema`; sanity-vector QA
   needs PyYAML. Check these on the actual host before claiming validation.
   `plan_extraction.py` requires a saved scout and `--use-cached-scout`:
   it does not perform an LLM extraction itself.
5. Independently check the design-critical extracted fields against the
   document, retaining source PDF hash and page/section evidence. Invalidate
   cached claims when the document/MPN/package changes.
6. Return proposed metadata and Evidence ID citations through Hardware Lead's
   shared-ledger publication contract. Extraction does not approve a part.

The supplier download skills are intentionally absent. Use a permitted
manufacturer source or an existing working copy; do not silently add APIs,
upload project files or commit PDFs. If an analyzer expects a `datasheets/`
folder beside a schematic, use a disposable analysis copy with that layout.

For provenance and updates see [the source lock](../kicad-happy.lock.json)
and [license](../KICAD-HAPPY-LICENSE). Preserve this project entrypoint when
updating upstream code.
