#!/usr/bin/env python3
"""Generate the bilingual catalog from the canonical skill/agent frontmatter."""
import argparse
import sys

import check_agent_frontmatter as lint

LABELS = {
    "en": {
        "title": "Skills catalog — ver2",
        "note": "Generated from frontmatter. Do not edit the inventories by hand.",
        "compact_case": "Pico PR8 vs. Q9 (Japanese, WIP): routing limits and size with mating plugs",
        "discipline": "Discipline", "phase": "Phase", "skills": "Skills (kind; consumers)",
    },
    "ja": {
        "title": "スキル一覧 — ver2",
        "note": "frontmatter から生成。スキル一覧を手編集しないでください。",
        "compact_case": "小型Picoの比較事例（WIP）：PR8とQ9の配線制約と相手プラグ込みの寸法",
        "discipline": "分野", "phase": "工程", "skills": "スキル（種別・利用する役割）",
        "cross": "分野横断", "electrical": "電気回路", "enclosure": "筐体",
        "firmware": "ファームウェア", "simulation": "シミュレーション",
        "requirements": "要件整理", "selection": "選定", "design": "設計",
        "verification": "検証", "review": "レビュー",
        "fabrication-assembly": "製造・組立", "bringup-test": "立ち上げ・試験",
    },
}


def render(language: str) -> str:
    labels = LABELS[language]
    consumers: dict[str, list[str]] = {}
    for agent in sorted(lint.AGENTS_DIR.glob("*.agent.md")):
        data = lint._read_frontmatter(agent)
        for name in data["metadata"]["skills"].split(","):
            consumers.setdefault(name.strip(), []).append(data["name"])
    skills = []
    for path in lint.skill_paths():
        data = lint._read_frontmatter(path)
        skills.append((data, path.relative_to(lint.REPO_ROOT).as_posix()))
    workflows = sum(data["metadata"]["kind"] == "workflow" for data, _ in skills)
    portable = len(skills) - workflows
    roles = len(list(lint.AGENTS_DIR.glob("*.agent.md")))
    inventory = (
        f"{workflows} project workflows + {portable} portable tool/guide skills; {roles} agent roles."
        if language == "en" else
        f"固有ワークフロー {workflows} 件、汎用 tool/guide {portable} 件、エージェント {roles} 役。"
    )
    rows = [
        f"# {labels['title']}", "",
        "[English](skills-catalog.md) | [日本語](skills-catalog.ja.md)", "",
        labels["note"], "",
        inventory, "",
        "`workflow`: `.github/skills/`; `tool` / `guide`: `plugins/hardware-maker-toolkit/skills/`.", "",
        f"[{labels['compact_case']}](reference-cases/pico-pr8-q9.md)", "",
        f"| {labels['discipline']} | {labels['phase']} | {labels['skills']} |",
        "|---|---|---|",
    ]
    for discipline in lint.DISCIPLINES:
        for phase in lint.PHASES:
            matching = sorted(
                ((d, p) for d, p in skills if d["metadata"]["discipline"] == discipline
                 and d["metadata"]["phase"] == phase),
                key=lambda item: item[0]["name"],
            )
            entries = []
            for data, path in matching:
                name = data["name"]
                owners = ", ".join(f"`{v}`" for v in consumers[name])
                entries.append(f"[`{name}`](../{path}) ({data['metadata']['kind']}; {owners})")
            rows.append(f"| {labels.get(discipline, discipline)} | {labels.get(phase, phase)} | {'<br>'.join(entries) or '—'} |")
    return "\n".join(rows) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    errors = lint.check_agents() + lint.check_skills() + lint.check_references() + lint.check_plugin()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    stale = []
    for language in LABELS:
        path = lint.REPO_ROOT / "docs" / ("skills-catalog.md" if language == "en" else "skills-catalog.ja.md")
        expected = render(language)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                stale.append(str(path.relative_to(lint.REPO_ROOT)))
        else:
            path.write_text(expected, encoding="utf-8")
    if stale:
        print("Stale catalogs: " + ", ".join(stale), file=sys.stderr)
        return 1
    print("OK: bilingual skills catalogs " + ("match frontmatter" if args.check else "generated"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
