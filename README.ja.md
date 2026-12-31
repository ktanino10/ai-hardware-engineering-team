# AI Hardware Engineering Team

[English](README.md) | [日本語](README.ja.md)

GitHub Copilot で使える**電子工作向けの汎用スキル15件**を配布しています。
日本語版と英語版で案内を切り替えても、正本は同じ
[`hardware-maker-toolkit`](plugins/hardware-maker-toolkit/) です。
[プラグイン定義](plugins/hardware-maker-toolkit/plugin.json)とスキルIDは日英共通です。

**[自分のプロジェクトで使う](#github-copilot-cli)** · [汎用スキル一覧](plugins/hardware-maker-toolkit/skills/) · [依頼例](#依頼例)

| 目的 | スキル |
|---|---|
| 部品を配置し、銅箔を配線する | [kicad-compact-lab](plugins/hardware-maker-toolkit/skills/kicad-compact-lab/SKILL.md)、[kicad-library-parts](plugins/hardware-maker-toolkit/skills/kicad-library-parts/SKILL.md)、[pcb-routing-guidelines](plugins/hardware-maker-toolkit/skills/pcb-routing-guidelines/SKILL.md) |
| 基板を検査し、出力を準備する | [kicad-cli-verification](plugins/hardware-maker-toolkit/skills/kicad-cli-verification/SKILL.md)、[pcb-layout-review](plugins/hardware-maker-toolkit/skills/pcb-layout-review/SKILL.md)、[pcb-fabrication-output](plugins/hardware-maker-toolkit/skills/pcb-fabrication-output/SKILL.md) |
| 基板とケーブルの収まりを調べる | [fusion-harness-lab](plugins/hardware-maker-toolkit/skills/fusion-harness-lab/SKILL.md)、[ecad-mcad-exchange](plugins/hardware-maker-toolkit/skills/ecad-mcad-exchange/SKILL.md) |
| 筐体を設計する | [parametric-cad-modeling](plugins/hardware-maker-toolkit/skills/parametric-cad-modeling/SKILL.md)、[freecad-automation](plugins/hardware-maker-toolkit/skills/freecad-automation/SKILL.md)、[fdm-design-for-printing](plugins/hardware-maker-toolkit/skills/fdm-design-for-printing/SKILL.md) |
| 回路や機構をシミュレーションする | [spice-circuit-simulation](plugins/hardware-maker-toolkit/skills/spice-circuit-simulation/SKILL.md)、[mujoco-cross-check](plugins/hardware-maker-toolkit/skills/mujoco-cross-check/SKILL.md) |
| ファームウェアと立ち上げ試験を準備する | [embedded-build-flash](plugins/hardware-maker-toolkit/skills/embedded-build-flash/SKILL.md)、[board-bringup-test](plugins/hardware-maker-toolkit/skills/board-bringup-test/SKILL.md) |

## GitHub Copilot CLI

**このリポジトリ内では手動導入不要です。** 表の `SKILL.md` を直接読むようエージェントに依頼します。
[リポジトリ固有のワークフロー17件](.github/skills/)と14の役割はプラグインには含みません。
[全32件のカタログ](docs/skills-catalog.ja.md)で工程と担当を確認できます。

**別のプロジェクトで使う場合**は、POSIX シェル、sparse checkout 対応の Git、
`copilot --help` に `--plugin-dir` がある Copilot CLI を使います。
利用先のルートで、隣に `../hardware-skills` がまだない状態から実行します。
動画一式を取得せず、プラグインとリポジトリ直下のファイルを取得できます。

```sh
git clone --filter=blob:none --depth 1 --sparse \
  https://github.com/ktanino10/ai-hardware-engineering-team.git ../hardware-skills &&
git -C ../hardware-skills sparse-checkout set plugins/hardware-maker-toolkit
```

取得した内容を確認し、同じ利用先のルートで次の2行を順に実行します。1行目は検出の確認、2行目は起動です。

```sh
copilot --plugin-dir ../hardware-skills/plugins/hardware-maker-toolkit skill list --json
copilot --plugin-dir ../hardware-skills/plugins/hardware-maker-toolkit
```

上記15件の `source` が `"plugin"`、`enabled` が `true` で、`path` が取得先の配下かを確認します。
他のスキルが表示されても構いません。起動後は `/skills list` でも確認できます。
[`--plugin-dir` はその起動時だけ有効](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating#test-your-plugin-with-github-copilot-cli)なので、
次回も起動の行を使います。[直接インストールは非推奨](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing#install-plugins)です。
組織がローカルプラグインを制限している場合はそのポリシーに従ってください。

### 依頼例

同梱の架空の入力例は Python 3.10 以上で試せます。CAD ソフトは不要です。

> `kicad-compact-lab` の `compact-1` 例で、Port を固定したまま base と small の面積と未配線の端点を比較して。基板は編集しないで。

> `fusion-harness-lab` の `references/example.json` で、エンコーダー線が曲げ半径を守って回転部と工具の空間を避けられるか調べて。ピン割り当ては未確認のままにして。

実設計の引き継ぎには同じ版の端子位置・向きを使います。スキルの検出はツールの動作確認とは別です。
モデルや教材は実機の導通を証明せず、製造や通電を許可しません。

## はじめに

このリポジトリは**マルチエージェント型ハードウェア開発フレームワーク**も提供します。
専門エージェントが要件整理から独立レビューまでを分担し、重要な技術的主張はメーカーの一次資料に結び付けます。
主要な意思決定には人間の明示的な承認が必要です。[構成と制約](docs/architecture.ja.md#18-ver2-のスキルとプラグイン)も参照してください。

[小型Picoの比較事例：2枚重ねのPR8と1枚統合のQ9](docs/reference-cases/pico-pr8-q9.md)では、
外接体積の削減率が部品付き基板で40.4%、相手プラグ外装を含めると3.5%でした。
Q9の6層HDIは別の工法仮説で、同梱の簡易探索による自動配線結果ではありません。

- **ドキュメントを読む**: [日本語ガイド一覧](docs/README.ja.md)／[英語ガイド一覧](docs/README.md)。
  説明文は言語別に分け、設計記録とエージェントの実行規約は共通の原本を参照します。
- **最初に確認**: [参加者向け案内](AGENTS.ja.md)で、対象作業の入口と既存コマンドを確認します。
- **今回の作業を区切る**: [作業実行契約](docs/work-execution.ja.md)で、入力の固定、担当範囲、
  進捗、共有ファイルの公開、停止条件を確認します。
- **必要な箇所だけ読む**: [構成ガイド](docs/architecture.ja.md)と[開発フロー](docs/workflow.ja.md)で、
  役割、証拠、ゲート、各段階の前提条件を確認します。毎回すべての過去記録を読む必要はありません。
- **設計を始める**: [make-circuit](docs/commands/make-circuit.ja.md)の開始プロンプトを使います。
- **組立を扱う**: [組立証拠](docs/assembly-evidence.ja.md)で、早期 WIP 証拠、Fusion の
  ネイティブ成果物と動画、承認後に公開する組立資料を区別します。
- **Cube の物理シミュレーション**: [実行・表示手順](simulation/README.md)と
  [シミュレーション契約](docs/simulation.ja.md)を参照します。
- **ブラウザーで見る**: [日本語の紹介ページ](https://ktanino10.github.io/ai-hardware-engineering-team/index.ja.html)。
  ダッシュボードの UI は EN/JA 切り替えに対応します。設計記録の本文は自動翻訳しません。
  [現在のRev5 v3](https://ktanino10.github.io/ai-hardware-engineering-team/rev5-full-assembly-v3/index.html)は
  外側からの段階表示と実収録Blender動画6本を同梱します。WIP / NOT ASSEMBLY READYです。
- **スキルの補助教材**: [日本語のアニーリング入門（2本）](https://ktanino10.github.io/ai-hardware-engineering-team/annealing/)／
  [英語の入門・Pico 事例（8本）](https://ktanino10.github.io/ai-hardware-engineering-team/annealing/en/)。
  2部品を動かす練習問題は動画を再生せずに試せます。Pico の配線結果や量子実機の測定値ではありません。\
  YouTube（日本語）: [Pico 小型化プロジェクト 02｜近道をやめると配線が通る？ 焼きなましと「通行料」（ショート・0:43）](https://youtube.com/shorts/XdCyhnmqAow)／
  [Pico 06｜小型化総集編（3:05）](https://youtu.be/k9lgbUh4pBk)／
  [焼きなまし法・古典編（3:06）](https://youtu.be/U19t9GXk2Qc)／
  [量子アニーリング（3:23）](https://youtu.be/yI5k-qFTr2Q)。

## エージェント（14役）

| 分野 | エージェント | 担当 |
|---|---|---|
| 電子回路 | [Hardware Lead](.github/agents/hardware-lead.agent.md) | 調整、依存関係、ゲート判断 |
| 電子回路 | [Component Engineer](.github/agents/component-engineer.agent.md) | 一次資料に基づく候補比較 |
| 電子回路 | [Circuit Engineer](.github/agents/circuit-engineer.agent.md) | 承認された部品による回路設計 |
| 電子回路 | [Hardware Reviewer](.github/agents/hardware-reviewer.agent.md) | 回路・PCB の独立レビュー |
| 電子回路 | [Power Engineer](.github/agents/power-engineer.agent.md) | 必要に応じたシステム電源構成 |
| 電子回路 | [PCB Engineer](.github/agents/pcb-engineer.agent.md) | WIP 物理インターフェース準備と承認後の PCB 設計 |
| 機械 | [Mechanical Lead](.github/agents/mechanical-lead.agent.md) | 形状設計と組立証拠 |
| 機械 | [Mechanical Reviewer](.github/agents/mechanical-reviewer.agent.md) | 形状・組立・製造条件の独立レビュー |
| 機械 | [Manufacturing Engineer](.github/agents/manufacturing-engineer.agent.md) | 構造上の前提を実現する製造条件 |
| ファームウェア | [Firmware Engineer](.github/agents/firmware-engineer.agent.md) | 実際のピン割り当てに沿ったドライバー実装 |
| ファームウェア | [Firmware Reviewer](.github/agents/firmware-reviewer.agent.md) | ドライバーの独立レビュー |
| 分野横断 | [Systems Engineer](.github/agents/systems-engineer.agent.md) | インターフェースと技術的トレードオフ |
| シミュレーション | [Simulation Engineer](.github/agents/simulation-engineer.agent.md) | 剛体モデル、計算、計算結果からの可視化 |
| シミュレーション | [Simulation Reviewer](.github/agents/simulation-reviewer.agent.md) | モデル・数値・実際の出力の独立レビュー |

最初の電子回路4役を基盤として、実際に必要になった責務だけを追加しています。
Power Engineer と Manufacturing Engineer は、電源の複雑さや構造部品の要件に応じて起用します。
PCB 専用の別レビュアーは作らず、Hardware Reviewer が独立評価を担当します。
シミュレーション内の制御は実機向け制御の実装ではなく、Control Engineer の新設も意味しません。
追加経緯は共通の [architecture-evolution.md](docs/architecture-evolution.md) に保存されています。

## リポジトリ構成

| パス | 内容 |
|---|---|
| `.github/` | 共通指示、パス別規則、役割、スキル、プロンプト、CI、CODEOWNERS |
| `requirements/` | 要件とトレーサビリティ |
| `datasheets/` | メーカー資料のメタデータと Evidence ID。著作権のある資料本体は含めない |
| `hardware/` | 回路、PCB、電源予算・構成、機械インターフェース、機械設計 |
| `bom/` | 部品候補の比較・選定記録 |
| `firmware/` | 基板別のドライバーレベル初期立ち上げコード |
| `simulation/` | 剛体モデル、固定入力、数値テスト、出力証拠、独立レビュー |
| `validation/` | レビュー、未解決課題、FMEA、ECO、変更影響、実機立ち上げ手順 |
| `docs/` | 構成、開発フロー、実行契約、評価方法、言語別の読者向け説明 |
| `tools/` | CI と証拠・実行契約のチェック |
| `plugins/` | 電子工作用 `hardware-maker-toolkit` の汎用スキル正本 |
| `visualization/` | GitHub Pages の紹介、回路・組立ビューアー、ダッシュボード |

## 原則

**一次資料優先**: 部品仕様を推測しません。数値の根拠をメーカー資料と Evidence ID で示し、
確認できない値は `UNKNOWN` とします。絶対最大定格、推奨動作条件、代表特性を混同しません。

**独立レビュー**: 自分の設計を自分だけで承認しません。
**完了を偽らない**: 未解決の `CRITICAL` がある設計を Design Complete としません。
全条件は[構成ガイドのゲート説明](docs/architecture.ja.md#8-design-complete-ゲート)を参照してください。

**人間の承認**: アーキテクチャ、主要部品、安全に関わる変更、大きな BOM 変更、
製造前、初回通電前などは人間が明示的に承認します。AI は開発支援者、人間が Chief Engineer です。

## ベンチマーク

最初の題材は **MCU + IMU + 電源**です。モータードライバー、リアクションホイール、
1軸・3軸の姿勢制御、立つ Cube へ向かうロードマップがあります。
現在の公開 WIP には3軸 Cube の設計と実行可能な独立したシミュレーターが含まれますが、
製作済み・実機認定済みという主張ではありません。フレームワーク自体は
組み込み、ロボティクス、IoT など別の開発にも再利用できます。

## 貢献する

他のセッションの worktree を妨げず、対象を限定したブランチで作業します。
[参加者向け案内](AGENTS.ja.md)、共通の[保守対応表](.github/copilot-instructions.md#maintenance-matrix)、
[PR テンプレート](.github/PULL_REQUEST_TEMPLATE.md)を使って、実際の結果と未実施事項・阻害要因を分けて報告します。
資料の体裁を整えるためだけに不要なツールや設定を導入しません。
独立レビュー、一次資料との対応、人間の承認、実機操作のゲートは翻訳後も変わりません。

## 参考文献

構成には [GitHub Docs](https://docs.github.com/en/copilot/reference/custom-agents-configuration)、
[Agent Skills](https://agentskills.io/specification)、
[github/awesome-copilot](https://github.com/github/awesome-copilot)、
[KiCad](https://docs.kicad.org/10.0/en/cli/cli.html)、
[build123d](https://github.com/build123d/build123d)、
[CadQuery](https://github.com/CadQuery/cadquery)、
[FreeCAD](https://wiki.freecad.org/FreeCAD_Scripting_Basics)、
[PlatformIO](https://github.com/platformio/platformio-core)、
[Zephyr](https://github.com/zephyrproject-rtos/zephyr)、
[MuJoCo](https://github.com/google-deepmind/mujoco) を参照しました。
URL・ライセンス・確認日・用途と第三者 MCP の評価は、共通の
[参照記録](docs/architecture.md#182-reference-register)に集約しています。
スター数だけで信頼性や安全性、動作を保証しません。
