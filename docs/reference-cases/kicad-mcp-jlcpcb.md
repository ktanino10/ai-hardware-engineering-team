# Reference case: KiCad MCP automated board design (JLCPCB article)

Uses [engineering-reference-learning](../../.github/skills/engineering-reference-learning/SKILL.md).
Original summary only; no article text, figures or screenshots are retained.

## Scope and status

- Case ID / author / date: `kicad-mcp-jlcpcb` / Copilot-assisted workflow
  maintenance / 2026-12-24.
- Guidance status: the human adoption decision for the limited procedure at
  `7e57a1a4` was given on 2026-12-24. Formal effect starts at the normal merge
  of [#86](https://github.com/ktanino10/ai-hardware-engineering-team/pull/86); until then it is a candidate.
- Human request: use this article as a reference for the existing Copilot
  skills and instructions. Baseline: `main` at
  `8f00e758c54a223118745a4083afccd80dea2428`.
- Protected/out of scope: no design, part, rule-value or gate change; no
  MCP/plugin installation or update; no routing scripts. The instruction
  states a self-contained minimum connectivity condition; it neither depends
  on nor changes open PR
  [#85](https://github.com/ktanino10/ai-hardware-engineering-team/pull/85)
  (head `52008c48a5fc831eee69b9f903928f9d5aafbb51`).
- Project adoption: repository workflow guidance only. Plugin installation
  is a separate step and is not recorded here.

## Source identity

| Key | Publisher, title, exact URL | Version/publication and retrieval date | Content SHA256 or why unavailable | Section/timebase, prototype and access limits |
|---|---|---|---|---|
| JLC-KMCP | JLCPCB blog (Japanese edition), KiCad MCP with Claude Code and KiCad 10, <https://jlcpcb.com/jp/blog/kicad-mcp-how-to-design-a-pcb-with-claude-code> | Rendered page byline: published and updated 2026-12-18. Retrieved 2026-12-24. The raw HTML also carries a CMS `createTime` field (2026-12-16 JST), which is not the publication date. | `64e2beb5c9a24207edb114714a7dc27b9e76d0b303d3aa8ce271558b29926c40` (260031 HTML bytes from one public fetch) | Safe setup and server comparison, workflow steps 1-4, problems table, ERC-versus-netlist section, cautions and FAQ. Prototype: one 2-layer buck-converter board in KiCad 10. Mutable vendor page; hash identifies this fetch only. |

`JLC-KMCP` is a case-local locator, not a design Evidence ID; any value later
used in a design decision still needs a registered Evidence ID.

## Observations and scope

| Class | Source locator | Concise observation/attributed claim/inference | Prototype, units, operating conditions and limits |
|---|---|---|---|
| PUBLISHED CLAIM | Setup sections | The author chose a server that starts read-only, reviewed and pinned it, used a local stdio connection and enabled writes only inside a dedicated Git-managed folder. | A different MCP server, version and client from ours. |
| PUBLISHED CLAIM | Step 1, problems, ERC section | Overlapping labels merged a current-sense net into a current-limit-set net; ERC warned but did not report a connectivity error. A pin-level comparison of the exported netlist against an expected connection table, fixed before the first edit, found it. | One buck-converter board; no independent verification. |
| PUBLISHED CLAIM | Steps 3-4, problems | A session-written router used an edge clearance different from the board rules, producing DRC errors; the first route ran a feedback trace beside the switching node; a placement batch ran twice and duplicated the outline. | Specific values, keep-outs and the router are the article's, not ours. |
| PUBLISHED CLAIM | Step 4, summary, cautions, FAQ | The final schematic reached zero ERC violations and the board zero DRC errors, with two silkscreen warnings left; the board was not fabricated or operated. DRC does not establish design intent or pin mapping. | No physical evidence. |
| OBSERVED | This session's tool discovery, 2026-12-24 | The listed `kicad` MCP tools are project, analysis, netlist extraction, BOM and DRC tools, not schematic/PCB authoring. | A tool list only; no tool was called, so this is not a working-state check. The tool failures recorded in `docs/architecture.md` §5.2 date from 2026-08-31 and are neither confirmed nor cleared here. |
| INFERENCE | Comparison with baseline | Existing guidance covers DRC/ERC limits and netlist checks but not write authorization scope, independent rule sourcing before automation, object-level checks after each batch, an independent expected netlist compared in both directions, or an explicit feedback/switching-node and duplicate-outline review check. | Workflow lessons only. |

## Transfer and actual next work

| Current gap and evidence/status | Transfers / does not transfer, with counterexample | Existing owner and next action | Output path/work item, baseline vs. candidate metric and review route |
|---|---|---|---|
| No rule that write capability needs explicit, scoped authorization (baseline guidance read; absent). | Transfers as a read-only default and worktree-scoped write assignment. Counterexample: a stdio-only server can still write to any file it can reach. | Workflow maintainer adds the rule. | [kicad-automation instructions](../../.github/instructions/kicad-automation.instructions.md); metric: rule absent vs. present; independent reader in the introducing PR. |
| Automation parameters not checked against independent sources before use, and replays not checked at object level (absent). | Transfers as "confirm parameters against approved design constraints and fabricator rules before placement/routing" (board settings written by the same tool do not count) and "after each batch, check both the file diff and the actual objects against the baseline". The article's values and router do not transfer. Counterexample: a diff made noisy by regenerated identifiers can hide a duplicated outline, and absence of a diff does not prove the intended edit was applied. | Workflow maintainer; PCB Engineer applies it on a real board. | Same instruction plus a step in the plugin `pcb-routing-guidelines` skill; same metric and review route. |
| Review lacks explicit feedback/switching-node separation and duplicate-outline checks (only general coupling/outline checks). | Transfers as review questions; criteria come from the actual manufacturer guidance and intended geometry. Counterexample: a designed cutout or panel outline is not a duplicate. | Hardware Reviewer applies it on a real board. | Plugin `pcb-layout-review` skill; same metric and review route. |
| Pin-level netlist comparison (`main` provides the native export; the endpoint procedure exists only in open, unmerged PR #85). | Transfers as a self-contained rule in the instruction: fix and record an expected netlist from independent approved sources before the first edit, re-export natively from the exact judged revision with recorded input and export hashes, then compare bidirectionally and one-to-one; any difference or missing record blocks. Example: if the sense net and the current-limit-set net are expected separately but appear merged, that is a mismatch. #85 is neither assumed nor changed. Counterexamples: equal net counts with swapped pins; a correct export from an earlier revision reused for the edited schematic, whose report and export hashes still agree. | Existing `kicad-cli-verification` owner for obtaining the export. | Instruction above; same metric and review route. |

## Comparison and review

- Executed comparison: NOT RUN. No KiCad design was changed or checked here.
- Changed variables: workflow guidance text only. Held constraints: all
  design, rule values, gates and the installed plugin. Negative cases: the
  counterexamples above. UNKNOWN: whether other MCP servers' write modes
  match ours; not assumed.
- Initial local review: rubber-duck reader in the coordinating session,
  2026-12-24, `8f00e758..ac967774` (6 files), verdict changes required:
  one-directional netlist check (fixed with independent expected netlist and
  bidirectional match), no root-level loader link (added), UUID-aware diff
  checks, independent rule sourcing, broader write scope and case alignment.
  A follow-up note limited the export to the native one or a report traceable
  to it, kept net identity, scoped the UUID remark to generators and moved
  rule confirmation before placement; addressed in `c285b6fb`.
- Local re-review of `c285b6fb`, a separate rubber-duck reader (correction
  only), 2026-12-24: the six connectivity
  cases (merge, equal-count swap, extra net, expected table built from
  generated output, MCP alone, correct native export) and the other items
  behaved as intended. One remaining path, reuse of an earlier revision's
  export, was closed by freeze records, exact-revision re-export and input
  hashes in `4df0a01b` and `7e57a1a4`.
- Final independent check: a separate read-only rubber-duck reader,
  2026-12-24, `c285b6fb..7e57a1a4` (2 files), the first independent check
  after the remaining path was found: no blocking issues; accepted as a
  written procedure at `7e57a1a4`. Noted limit: the revision binding may
  stop conservatively when only unrelated commits intervene; kept as a
  safe-side restriction, not relaxed.
- These are procedure reviews, not design, hardware or physical-operation
  approval, and not GitHub approving reviews. Introducing PR: [#86](https://github.com/ktanino10/ai-hardware-engineering-team/pull/86).
- Re-review trigger: a change to the article, our KiCad MCP surface or PR #85.
  Supersedes no earlier case.
- Any actual design change follows existing owner, reviewer, ECO and human
  gates; this guidance review does not substitute for them.
