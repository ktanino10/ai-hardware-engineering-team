# Reference case: KiCad MCP automated board design (JLCPCB article)

Uses [engineering-reference-learning](../../.github/skills/engineering-reference-learning/SKILL.md).
Original summary only; no article text, figures or screenshots are retained.

## Scope and status

- Author/date: Copilot-assisted workflow maintenance, 2026-12-24.
- Guidance: **CANDIDATE** until independent review and human PR approval/merge.
- Human request: use this article as a reference for the existing Copilot
  skills and instructions. Baseline: `main` at
  `8f00e758c54a223118745a4083afccd80dea2428`.
- Protected/out of scope: no design, part, rule-value or gate change; no
  MCP/plugin installation or update; no routing scripts. The stronger
  native-netlist endpoint policy is in open PR
  [#85](https://github.com/ktanino10/ai-hardware-engineering-team/pull/85)
  (head `52008c48a5fc831eee69b9f903928f9d5aafbb51`) and is referenced, not
  duplicated or changed here.
- Project adoption: NOT IMPLEMENTED in the installed plugin; candidate
  repository edits only.

## Source identity

| Key | Publisher, title, exact URL | Version and retrieval date | Content SHA256 | Applicable sections and limits |
|---|---|---|---|---|
| JLC-KMCP | JLCPCB blog (Japanese edition), KiCad MCP with Claude Code and KiCad 10, <https://jlcpcb.com/jp/blog/kicad-mcp-how-to-design-a-pcb-with-claude-code> | Rendered page byline: published and updated 2026-12-18. Retrieved 2026-12-24. The raw HTML also carries a CMS `createTime` field (2026-12-16 JST), which is not the publication date. | `64e2beb5c9a24207edb114714a7dc27b9e76d0b303d3aa8ce271558b29926c40` (260031 HTML bytes from one public fetch) | Safe setup and server comparison, workflow steps 1-4, problems table, ERC-versus-netlist section, cautions and FAQ. Mutable vendor page; hash identifies this fetch only. |

## Observations and scope

| Class | Source locator | Concise observation/attributed claim/inference | Limits |
|---|---|---|---|
| PUBLISHED CLAIM | Setup sections | The author chose a server that starts read-only, reviewed and pinned it, used a local stdio connection and enabled writes only inside a dedicated Git-managed folder. | A different MCP server, version and client from ours. |
| PUBLISHED CLAIM | Step 1, problems, ERC section | Overlapping labels merged a current-sense net into a current-limit-set net; ERC warned but did not report a connectivity error. A pin-level comparison of the exported netlist found it. | One buck-converter board; no independent verification. |
| PUBLISHED CLAIM | Steps 3-4, problems | A session-written router used an edge clearance different from the board rules, producing DRC errors; the first route ran a feedback trace beside the switching node; a placement batch ran twice and duplicated the outline. | Specific values, keep-outs and the router are the article's, not ours. |
| PUBLISHED CLAIM | Step 4, summary, cautions, FAQ | The final schematic reached zero ERC violations and the board zero DRC errors, with two silkscreen warnings left; the board was not fabricated or operated. DRC does not establish design intent or pin mapping. | No physical evidence. |
| OBSERVED | This session's tool discovery | The connected `kicad` MCP surface offers project, analysis, netlist extraction, BOM and DRC tools, not schematic/PCB authoring. | Session-specific; re-verify per `docs/architecture.md` §5.2. |
| INFERENCE | Comparison with baseline | Existing guidance covers DRC/ERC limits and netlist checks but not write authorization scope, rule sourcing for automation, replay duplication or an explicit feedback/switching-node and duplicate-outline review check. | Workflow lessons only. |

## Transfer and actual next work

| Gap | Transfers / does not transfer | Owner and output |
|---|---|---|
| No rule that write capability needs explicit, scoped authorization. | Transfers as a read-only default and worktree-scoped write assignment. Counterexample: a stdio-only server can still write to any file it can reach. | Workflow maintainer: [kicad-automation instructions](../../.github/instructions/kicad-automation.instructions.md). |
| Automation parameters and replays unchecked against project rules. | Transfers as "source rules from the board" and "inspect diff after replay". The article's values and router do not transfer. | Same instruction plus a step in the plugin `pcb-routing-guidelines` skill. |
| Review lacks explicit feedback/switching-node separation and duplicate-outline checks. | Transfers as review questions; separation criteria come from the actual manufacturer guidance. | Plugin `pcb-layout-review` skill; Hardware Reviewer applies it on a real board. |
| Pin-level netlist comparison. | Transfers as a short self-contained rule in the instruction: compare expected reference/pin sets per net with the native KiCad export. The fuller endpoint decision procedure is proposed in open PR #85 and is not duplicated here. | Instruction above; existing `kicad-cli-verification` owner for obtaining the export. |

## Comparison and review

- Executed comparison: NOT RUN. No KiCad design was changed or checked here.
- Independent review, reviewed commit and introducing PR: **PENDING**.
  Human promotion: **PENDING**.
- Re-review if the article, our KiCad MCP surface or PR #85 changes. Any
  later design change follows existing owner, reviewer, ECO and human gates.
