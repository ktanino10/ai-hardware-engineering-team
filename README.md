# AI Hardware Engineering Team

[English](README.md) | [日本語](README.ja.md)

A reusable, multi-agent **Hardware Engineering Framework** built on GitHub
Copilot: specialized AI agents (not one AI doing everything) carry a
hardware design from requirements through independent review, with every
non-trivial claim grounded in manufacturer datasheets and every major
decision gated by explicit human approval.

This is not "have an AI write a plausible-looking circuit." It's a process:
different agents own different responsibilities so mistakes get caught by a
*different* reasoning pass than the one that made them, and every decision
leaves an evidence trail a human can audit later.

## Start here

- **Choose a language**: [English documentation](docs/README.md) /
  [日本語ドキュメント](docs/README.ja.md). Reader guides are separate from
  shared engineering records and executable agent instructions.
- **Explore in a browser**: [English visualizations](https://ktanino10.github.io/ai-hardware-engineering-team/) /
  [日本語の紹介](https://ktanino10.github.io/ai-hardware-engineering-team/index.ja.html).
  The dashboard has EN/JA interface text; source records remain unchanged.
  [Current Rev5 v3](https://ktanino10.github.io/ai-hardware-engineering-team/rev5-full-assembly-v3/index.html)
  adds outside-first views and six recorded Blender clips; WIP / NOT ASSEMBLY READY.
- **Read first**: [`AGENTS.md`](AGENTS.md) — concise navigation, existing
  commands and the source of truth for each kind of work.
- **For this run**: [`docs/work-execution.md`](docs/work-execution.md) —
  bounded tasks, frozen inputs, progress, shared publication and stop conditions.
- **As needed**: [`docs/architecture.md`](docs/architecture.md) and
  [`docs/workflow.md`](docs/workflow.md) — roles, evidence, gates,
  phase-specific prerequisites and conflict resolution. Read the applicable
  sections rather than loading all historical guidance for every task.
- **To start a design cycle**: [`docs/commands/make-circuit.md`](docs/commands/make-circuit.md)
  has a copy-pasteable kickoff prompt.
- **For assemblies**: [`docs/assembly-evidence.md`](docs/assembly-evidence.md)
  defines early WIP assembly evidence, requested Fusion native/video
  deliverables and separately gated approved documentation.
- **For cube physics**: [`simulation/README.md`](simulation/README.md) has
  Japanese run/view instructions for the working three-wheel MuJoCo
  simulator; [`docs/simulation.md`](docs/simulation.md) defines its WIP
  source/evidence and independent-review boundaries.

## The agents (15)

| Discipline | Agent | Spec |
|---|---|---|
| Electronics | Hardware Engineering Lead / Orchestrator | [`.github/agents/hardware-lead.agent.md`](.github/agents/hardware-lead.agent.md) |
| Electronics | Component Engineer | [`.github/agents/component-engineer.agent.md`](.github/agents/component-engineer.agent.md) |
| Electronics | Circuit Engineer | [`.github/agents/circuit-engineer.agent.md`](.github/agents/circuit-engineer.agent.md) |
| Electronics | Circuit Verification Engineer | [`.github/agents/circuit-verification-engineer.agent.md`](.github/agents/circuit-verification-engineer.agent.md) |
| Electronics | Hardware Reviewer (independent) | [`.github/agents/hardware-reviewer.agent.md`](.github/agents/hardware-reviewer.agent.md) |
| Electronics *(Phase 3)* | Power Engineer | [`.github/agents/power-engineer.agent.md`](.github/agents/power-engineer.agent.md) |
| Electronics *(Phase 6)* | PCB Engineer | [`.github/agents/pcb-engineer.agent.md`](.github/agents/pcb-engineer.agent.md) |
| Mechanical *(Phase 1)* | Mechanical Lead | [`.github/agents/mechanical-lead.agent.md`](.github/agents/mechanical-lead.agent.md) |
| Mechanical *(Phase 1)* | Mechanical Reviewer (independent) | [`.github/agents/mechanical-reviewer.agent.md`](.github/agents/mechanical-reviewer.agent.md) |
| Mechanical *(Phase 4)* | Manufacturing Engineer | [`.github/agents/manufacturing-engineer.agent.md`](.github/agents/manufacturing-engineer.agent.md) |
| Firmware *(Phase 2)* | Firmware Engineer | [`.github/agents/firmware-engineer.agent.md`](.github/agents/firmware-engineer.agent.md) |
| Firmware *(Phase 5)* | Firmware Reviewer (independent) | [`.github/agents/firmware-reviewer.agent.md`](.github/agents/firmware-reviewer.agent.md) |
| Cross-discipline *(Phase 7)* | Systems Engineer | [`.github/agents/systems-engineer.agent.md`](.github/agents/systems-engineer.agent.md) |
| Simulation *(initial rigid-body scope)* | Simulation Engineer | [`.github/agents/simulation-engineer.agent.md`](.github/agents/simulation-engineer.agent.md) |
| Simulation *(initial rigid-body scope)* | Simulation Reviewer (independent) | [`.github/agents/simulation-reviewer.agent.md`](.github/agents/simulation-reviewer.agent.md) |

Electronics is the original 4-agent MVP, extended with the Power
Engineer (Phase 3, engaged only when a project's power complexity warrants
it) and PCB Engineer (Phase 6, schematic-to-layout handoff — independent
review is Hardware Reviewer's own extended checklist, not a separate PCB
Reviewer agent). Mechanical and Firmware were added later as new top-level
disciplines, once each one's own trigger condition was met (never
speculatively), and each has since grown its own second agent (Manufacturing
Engineer extending Mechanical Reviewer's checklist; Firmware Reviewer as a
genuinely new independent reviewer) — see `docs/architecture.md` §3/§14 and
`docs/architecture-evolution.md` §31/§32/§33/§35/§36/§37.
Systems Engineering owns boundary judgment (§44). The Simulation pair (§45)
adds early rigid-body calculations and visualization, including a
simulation-only controller, without adding a production Control Engineer.
Circuit Verification Engineer now supplies bounded native KiCad/SPICE
evidence; Hardware Reviewer retains independent judgment with read/search/web
tools only, and Hardware Lead publishes its findings.

## KiCad skills (project scope)

Four dependency-complete skills from MIT-licensed
[kicad-happy](https://github.com/aklofas/kicad-happy) are installed in
`.github/skills/`: `kicad`, `datasheets`, `spice` and `bom`.
[The lock](.github/skills/kicad-happy.lock.json) pins the source commit.
Short project entrypoints preserve this framework's rules; full upstream
instructions remain in each skill's `UPSTREAM.md` for selective reference.

The old `datasheet-analysis` skill is removed from discovery after moving
its complete evidence procedure into `datasheets/references/project-evidence.md`.
Selection, schematic design, PCB layout and hardware-review policy skills
remain because they own decisions/gates, not duplicate tool execution.
Mechanical, firmware and rigid-body responsibilities are unchanged.

Open this revision of the repository in a new Copilot session to discover
the profiles and skills; verify with `gh skill list --dir .github/skills`.
This is **project-local**, not a change to personal `~/.copilot` settings.
Python 3.10+ is needed for the bundled scripts; native KiCad and SPICE checks
require their actual executables. Extraction merge/validation additionally
needs `jsonschema`. Missing required tools are reported, not installed globally
or counted as passes. No new MCP, supplier account or ordering skill is added.

Do not blindly run `gh skill update` over the adapted entrypoints. Review a
new pinned upstream revision, preserve local policy and licensing, and run
`python3 tools/check_agent_frontmatter.py` plus
`PYTHONPATH=tools python3 -m unittest tools.tests.test_electronics_workflow`.

## Repository layout

```
.github/            Copilot instructions, path-scoped rules, custom agent
                     profiles, agent skills, reusable prompts, CI gate
                     workflow, CODEOWNERS
requirements/        Requirements + requirements traceability matrix
datasheets/          Datasheet METADATA only (never the actual copyrighted
                     files — see datasheets/README.md) + Evidence ID log
hardware/            Schematic / PCB artifacts + system power budget +
                     power architecture (Phase 3) + Electronics->Mechanical
                     interface + mechanical/ design artifacts (Phase 1)
bom/                 Component selection / comparison records
firmware/            Driver-level bring-up firmware, one subdirectory per
                     board (Phase 2)
simulation/          Rigid-body model/runner, frozen WIP intake, numerical
                     tests, plotted/video evidence and independent reviews
validation/          Reviews, open issues, FMEA, change log (ECO), change
                     impact matrix, bring-up procedure
docs/                Architecture, workflow, evaluation methodology,
                     standard kickoff prompt
tools/               CI gate parser scripts
```

## Key principles

- **Source of Truth**: never guess a spec. Every number traces to a
  manufacturer datasheet (Evidence ID), or is marked `UNKNOWN`.
- **Independent review**: the Hardware Reviewer did not design the circuit
  and actively tries to break it.
- **No fake completion**: a design cannot be marked complete with an
  unresolved CRITICAL finding — enforced by both process and CI
  (`.github/workflows/hardware-gate.yml`).
- **Human-in-the-loop**: architecture, key components, safety-critical
  changes, major BOM changes, pre-fabrication, and pre-power-on all require
  explicit human approval. AI is the Engineering Assistant; the human is
  the Chief Engineer.

## Benchmark project

First benchmark: **MCU + IMU + Power Supply**. The roadmap progresses through
motor drivers, reaction wheels and 1-axis/3-axis attitude control toward a
standing "Cube" — see `docs/architecture.md` §11. Current WIP work includes
a three-axis cube design and a runnable, separately labeled simulator;
neither is a claim of built/qualified hardware. The framework
itself stays reusable for any embedded/robotics/IoT hardware project, not
just this one.

## Contributing

Work on a focused branch without interrupting another session's worktree.
Follow [AGENTS.md](AGENTS.md) for the existing scope-appropriate commands and
the [maintenance matrix](.github/copilot-instructions.md#maintenance-matrix)
for affected documentation/consumers. Open a PR using
[the contribution template](.github/PULL_REQUEST_TEMPLATE.md), recording
actual results, unperformed work and remaining blockers separately.
Do not install a generic tool stack or rewrite existing configuration just
to complete an asset checklist. Engineering changes retain independent
review, source provenance and all named human/physical gates.
