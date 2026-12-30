# スキル一覧 — ver2

[English](skills-catalog.md) | [日本語](skills-catalog.ja.md)

frontmatter から生成。スキル一覧を手編集しないでください。

固有ワークフロー 17 件、汎用 tool/guide 15 件、エージェント 14 役。

`workflow`: `.github/skills/`; `tool` / `guide`: `plugins/hardware-maker-toolkit/skills/`.

[小型Picoの比較事例（WIP）：PR8とQ9の配線制約と相手プラグ込みの寸法](reference-cases/pico-pr8-q9.md)

| 分野 | 工程 | スキル（種別・利用する役割） |
|---|---|---|
| 分野横断 | 要件整理 | [`engineering-reference-learning`](../.github/skills/engineering-reference-learning/SKILL.md) (workflow; `hardware-lead`)<br>[`requirements-engineering`](../.github/skills/requirements-engineering/SKILL.md) (workflow; `hardware-lead`) |
| 分野横断 | 選定 | [`datasheet-analysis`](../.github/skills/datasheet-analysis/SKILL.md) (workflow; `circuit-engineer`, `component-engineer`, `power-engineer`) |
| 分野横断 | 設計 | — |
| 分野横断 | 検証 | [`systems-integration`](../.github/skills/systems-integration/SKILL.md) (workflow; `systems-engineer`) |
| 分野横断 | レビュー | — |
| 分野横断 | 製造・組立 | — |
| 分野横断 | 立ち上げ・試験 | — |
| 電気回路 | 要件整理 | — |
| 電気回路 | 選定 | [`component-selection`](../.github/skills/component-selection/SKILL.md) (workflow; `component-engineer`)<br>[`kicad-library-parts`](../plugins/hardware-maker-toolkit/skills/kicad-library-parts/SKILL.md) (tool; `circuit-engineer`, `component-engineer`) |
| 電気回路 | 設計 | [`kicad-compact-lab`](../plugins/hardware-maker-toolkit/skills/kicad-compact-lab/SKILL.md) (tool; `pcb-engineer`)<br>[`pcb-layout`](../.github/skills/pcb-layout/SKILL.md) (workflow; `pcb-engineer`)<br>[`pcb-routing-guidelines`](../plugins/hardware-maker-toolkit/skills/pcb-routing-guidelines/SKILL.md) (guide; `pcb-engineer`)<br>[`power-architecture`](../.github/skills/power-architecture/SKILL.md) (workflow; `power-engineer`)<br>[`schematic-design`](../.github/skills/schematic-design/SKILL.md) (workflow; `circuit-engineer`) |
| 電気回路 | 検証 | [`kicad-cli-verification`](../plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md) (tool; `circuit-engineer`, `hardware-reviewer`, `pcb-engineer`) |
| 電気回路 | レビュー | [`hardware-review`](../.github/skills/hardware-review/SKILL.md) (workflow; `hardware-reviewer`)<br>[`pcb-layout-review`](../plugins/hardware-maker-toolkit/skills/pcb-layout-review/SKILL.md) (guide; `hardware-reviewer`) |
| 電気回路 | 製造・組立 | [`pcb-fabrication-output`](../plugins/hardware-maker-toolkit/skills/pcb-fabrication-output/SKILL.md) (tool; `pcb-engineer`) |
| 電気回路 | 立ち上げ・試験 | [`board-bringup-test`](../plugins/hardware-maker-toolkit/skills/board-bringup-test/SKILL.md) (guide; `hardware-lead`, `power-engineer`) |
| 筐体 | 要件整理 | — |
| 筐体 | 選定 | — |
| 筐体 | 設計 | [`enclosure-design`](../.github/skills/enclosure-design/SKILL.md) (workflow; `mechanical-lead`)<br>[`freecad-automation`](../plugins/hardware-maker-toolkit/skills/freecad-automation/SKILL.md) (tool; `mechanical-lead`)<br>[`fusion-harness-lab`](../plugins/hardware-maker-toolkit/skills/fusion-harness-lab/SKILL.md) (tool; `mechanical-lead`)<br>[`parametric-cad-modeling`](../plugins/hardware-maker-toolkit/skills/parametric-cad-modeling/SKILL.md) (tool; `mechanical-lead`) |
| 筐体 | 検証 | [`ecad-mcad-exchange`](../plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md) (tool; `mechanical-lead`, `mechanical-reviewer`, `pcb-engineer`, `systems-engineer`) |
| 筐体 | レビュー | [`mechanical-review`](../.github/skills/mechanical-review/SKILL.md) (workflow; `mechanical-reviewer`) |
| 筐体 | 製造・組立 | [`fdm-design-for-printing`](../plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md) (guide; `manufacturing-engineer`, `mechanical-lead`, `mechanical-reviewer`)<br>[`manufacturing-process-specification`](../.github/skills/manufacturing-process-specification/SKILL.md) (workflow; `manufacturing-engineer`)<br>[`mechanical-visualization`](../.github/skills/mechanical-visualization/SKILL.md) (workflow; `mechanical-lead`) |
| 筐体 | 立ち上げ・試験 | — |
| ファームウェア | 要件整理 | — |
| ファームウェア | 選定 | — |
| ファームウェア | 設計 | [`firmware-bringup`](../.github/skills/firmware-bringup/SKILL.md) (workflow; `firmware-engineer`) |
| ファームウェア | 検証 | — |
| ファームウェア | レビュー | [`firmware-review`](../.github/skills/firmware-review/SKILL.md) (workflow; `firmware-reviewer`) |
| ファームウェア | 製造・組立 | — |
| ファームウェア | 立ち上げ・試験 | [`embedded-build-flash`](../plugins/hardware-maker-toolkit/skills/embedded-build-flash/SKILL.md) (tool; `firmware-engineer`, `firmware-reviewer`) |
| シミュレーション | 要件整理 | — |
| シミュレーション | 選定 | — |
| シミュレーション | 設計 | [`rigid-body-simulation`](../.github/skills/rigid-body-simulation/SKILL.md) (workflow; `simulation-engineer`) |
| シミュレーション | 検証 | [`mujoco-cross-check`](../plugins/hardware-maker-toolkit/skills/mujoco-cross-check/SKILL.md) (tool; `simulation-engineer`, `simulation-reviewer`)<br>[`spice-circuit-simulation`](../plugins/hardware-maker-toolkit/skills/spice-circuit-simulation/SKILL.md) (tool; `circuit-engineer`) |
| シミュレーション | レビュー | [`simulation-review`](../.github/skills/simulation-review/SKILL.md) (workflow; `simulation-reviewer`) |
| シミュレーション | 製造・組立 | — |
| シミュレーション | 立ち上げ・試験 | — |
