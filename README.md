# AI Hardware Engineering Team

[English](README.md) | [日本語](README.ja.md)

Choose from **15 hardware skills for GitHub Copilot**. English and Japanese
share one [`hardware-maker-toolkit` plugin](plugins/hardware-maker-toolkit/),
one [manifest](plugins/hardware-maker-toolkit/plugin.json) and the same skill IDs.

**[Use in your project](#github-copilot-cli)** · [Browse the 15 skills](plugins/hardware-maker-toolkit/skills/) · [Examples](#example-requests)

| Task | Skills |
|---|---|
| Place parts and route copper | [kicad-compact-lab](plugins/hardware-maker-toolkit/skills/kicad-compact-lab/SKILL.md), [kicad-library-parts](plugins/hardware-maker-toolkit/skills/kicad-library-parts/SKILL.md), [pcb-routing-guidelines](plugins/hardware-maker-toolkit/skills/pcb-routing-guidelines/SKILL.md) |
| Check a board and prepare outputs | [kicad-cli-verification](plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md), [pcb-layout-review](plugins/hardware-maker-toolkit/skills/pcb-layout-review/SKILL.md), [pcb-fabrication-output](plugins/hardware-maker-toolkit/skills/pcb-fabrication-output/SKILL.md) |
| Fit boards and cables | [fusion-harness-lab](plugins/hardware-maker-toolkit/skills/fusion-harness-lab/SKILL.md), [ecad-mcad-exchange](plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md) |
| Model an enclosure | [parametric-cad-modeling](plugins/hardware-maker-toolkit/skills/parametric-cad-modeling/SKILL.md), [freecad-automation](plugins/hardware-maker-toolkit/skills/freecad-automation/SKILL.md), [fdm-design-for-printing](plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md) |
| Simulate a circuit or mechanism | [spice-circuit-simulation](plugins/hardware-maker-toolkit/skills/spice-circuit-simulation/SKILL.md), [mujoco-cross-check](plugins/hardware-maker-toolkit/skills/mujoco-cross-check/SKILL.md) |
| Prepare firmware and bench tests | [embedded-build-flash](plugins/hardware-maker-toolkit/skills/embedded-build-flash/SKILL.md), [board-bringup-test](plugins/hardware-maker-toolkit/skills/board-bringup-test/SKILL.md) |

## GitHub Copilot CLI

**In this repository:** no manual installation. Ask an agent to read the
linked `SKILL.md` directly. The [17 project workflows](.github/skills/) and
14 agent roles are separate from the plugin. The [full catalog](docs/skills-catalog.md)
maps both sets of skills to their phases and users.

**In another project:** start in that project's root with a POSIX shell,
Git with sparse checkout and a Copilot CLI that lists `--plugin-dir` in
`copilot --help`. Use a new sibling directory, `../hardware-skills`. This
fetches the toolkit and top-level files without the video collection.

```sh
git clone --filter=blob:none --depth 1 --sparse \
  https://github.com/ktanino10/ai-hardware-engineering-team.git ../hardware-skills &&
git -C ../hardware-skills sparse-checkout set plugins/hardware-maker-toolkit
```

Review the files before loading them. From the same project root, check
discovery, then start a session:

```sh
copilot --plugin-dir ../hardware-skills/plugins/hardware-maker-toolkit skill list --json
copilot --plugin-dir ../hardware-skills/plugins/hardware-maker-toolkit
```

Look for the 15 IDs above with `source: "plugin"`, `enabled: true` and paths
under that checkout. Other skills may also appear. In the session, use
`/skills list`. Repeat the last command for each new session:
[`--plugin-dir` does not install the plugin](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating#test-your-plugin-with-github-copilot-cli).
[Direct installs are deprecated](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing#install-plugins).
Follow your organization's policy if local plugins are restricted.

### Example requests

Try either bundled synthetic example with Python 3.10+ and no CAD software:

> Use `kicad-compact-lab` with its `compact-1` example. Keep Port fixed and compare the base and small outlines by area and unrouted endpoints. Don't edit the board.

> Use `fusion-harness-lab` with its `references/example.json`. Can the encoder cable avoid the wheel sweep and tool space while respecting the bend radius? Leave pin assignments unverified.

For a real handoff, use connector positions and orientations from the same
board revision. Discovery does not verify tool availability. Neither a model
nor a lesson proves physical continuity or authorizes fabrication or power-on.

## Start here

This repository also provides a multi-agent **Hardware Engineering Framework**.
Specialists carry a design from requirements through independent review.
Technical claims need manufacturer sources and major decisions need human
approval. See [usage and limits](docs/architecture.md#18-ver2-skills-and-plugin).

The [Pico case study: stacked PR8 vs. single-board Q9 (Japanese)](docs/reference-cases/pico-pr8-q9.md)
reports a 40.4% reduction in bounding volume for the populated boards, but only
3.5% with mating plug housings included. Q9 assumes a separate six-layer HDI
process; the bundled search does not route HDI boards.

- **Choose a language**: [English documentation](docs/README.md) /
  [日本語ドキュメント](docs/README.ja.md). Reader guides are separate from
  shared engineering records and executable agent instructions.
- **Explore in a browser**: [English visualizations](https://ktanino10.github.io/ai-hardware-engineering-team/) /
  [日本語の紹介](https://ktanino10.github.io/ai-hardware-engineering-team/index.ja.html).
  The dashboard has EN/JA interface text; source records remain unchanged.
  [Current Rev5 v3](https://ktanino10.github.io/ai-hardware-engineering-team/rev5-full-assembly-v3/index.html)
  adds outside-first views and six recorded Blender clips; WIP / NOT ASSEMBLY READY.
- **Optional skill examples**: [English lessons and Pico study (8 videos)](https://ktanino10.github.io/ai-hardware-engineering-team/annealing/en/) /
  [日本語のアニーリング入門（2本）](https://ktanino10.github.io/ai-hardware-engineering-team/annealing/).
  Try the two-part placement puzzle without playing a video. The model is
  neither a Pico routing result nor a quantum hardware measurement.\
  YouTube (English): [Pico 02: When the shortest PCB trace gets in the way (Short, 0:46)](https://youtube.com/shorts/JVemx4nXM7k) /
  [Pico 06: A smaller Pico PCB, the same box (recap, 3:47)](https://youtu.be/e4Bd2TT_ObA) /
  [Simulated annealing (3:36)](https://youtu.be/Df4HBFBxpEw) /
  [Quantum annealing (4:06)](https://youtu.be/4FkGhqe3btc).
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

## The agents (14)

| Discipline | Agent | Spec |
|---|---|---|
| Electronics | Hardware Engineering Lead / Orchestrator | [`.github/agents/hardware-lead.agent.md`](.github/agents/hardware-lead.agent.md) |
| Electronics | Component Engineer | [`.github/agents/component-engineer.agent.md`](.github/agents/component-engineer.agent.md) |
| Electronics | Circuit Engineer | [`.github/agents/circuit-engineer.agent.md`](.github/agents/circuit-engineer.agent.md) |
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

Electronics is the original 4-agent MVP, extended to 6 with the Power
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
plugins/             Single-source hardware-maker-toolkit reusable skills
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

## References

The ver2 organization uses [GitHub Docs](https://docs.github.com/en/copilot/reference/custom-agents-configuration),
[Agent Skills](https://agentskills.io/specification),
[github/awesome-copilot](https://github.com/github/awesome-copilot),
[KiCad](https://docs.kicad.org/10.0/en/cli/cli.html),
[build123d](https://github.com/build123d/build123d),
[CadQuery](https://github.com/CadQuery/cadquery),
[FreeCAD](https://wiki.freecad.org/FreeCAD_Scripting_Basics),
[PlatformIO](https://github.com/platformio/platformio-core),
[Zephyr](https://github.com/zephyrproject-rtos/zephyr) and
[MuJoCo](https://github.com/google-deepmind/mujoco).
The [reference register](docs/architecture.md#182-reference-register) records
URLs, licenses, verification dates and actual use, including secondary MCP
evaluations. Popularity is not a safety or compatibility endorsement.
