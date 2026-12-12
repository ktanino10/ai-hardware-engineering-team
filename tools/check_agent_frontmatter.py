#!/usr/bin/env python3
"""CI lint for .github/agents/*.agent.md and .github/skills/*/SKILL.md frontmatter.

Enforces the GitHub Copilot custom-agent and agent-skill spec's required
frontmatter fields, so a future contributor can't silently regress into the
same mismatch this repo's PR #2 and PR #3 had to fix by hand:
  - docs.github.com/en/copilot/reference/custom-agents-configuration
    (.agent.md requires a non-empty `description`)
  - docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/
    customize-cloud-agent/add-skills
    (SKILL.md requires non-empty `name` + `description`; `name` must be
    lowercase/hyphenated and match its directory name)

This is a repo-hygiene guard, not a Mechanical-domain-specific check --
it covers every current and future agent/skill file equally, regardless of
which discipline added it.
"""
from __future__ import annotations

import pathlib
import re
import sys
import json

import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
AGENTS_DIR = REPO_ROOT / ".github" / "agents"
SKILLS_DIR = REPO_ROOT / ".github" / "skills"
PLUGIN_DIR = REPO_ROOT / "plugins" / "hardware-maker-toolkit"
DISCIPLINES = ("cross", "electrical", "enclosure", "firmware", "simulation")
PHASES = (
    "requirements", "selection", "design", "verification", "review",
    "fabrication-assembly", "bringup-test",
)
KINDS = ("workflow", "tool", "guide")

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _read_frontmatter(path: pathlib.Path) -> dict | None:
    """Return the parsed YAML frontmatter dict, or None if none is present."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    try:
        data = yaml.safe_load(parts[1])
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid YAML frontmatter: {exc}") from exc
    return data if isinstance(data, dict) else None


def skill_paths() -> list[pathlib.Path]:
    return sorted([
        *SKILLS_DIR.glob("*/SKILL.md"),
        *(PLUGIN_DIR / "skills").glob("*/SKILL.md"),
    ])


def _description(data: dict, path: pathlib.Path) -> list[str]:
    value = data.get("description")
    label = str(path.relative_to(REPO_ROOT))
    if not isinstance(value, str) or not value.strip() or len(value) > 1024:
        return [f"{label}: description must be a nonempty string of at most 1024 characters"]
    if not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", value):
        return [f"{label}: description requires Japanese trigger words"]
    return []


def _metadata(data: dict, path: pathlib.Path) -> tuple[dict, list[str]]:
    value = data.get("metadata")
    if not isinstance(value, dict) or not value or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in value.items()
    ):
        return {}, [f"{path.relative_to(REPO_ROOT)}: metadata must be a nonempty string map"]
    return value, []


def check_agents() -> list[str]:
    violations: list[str] = []
    if not AGENTS_DIR.exists():
        return violations
    for path in sorted(AGENTS_DIR.glob("*.agent.md")):
        try:
            data = _read_frontmatter(path)
        except ValueError as exc:
            violations.append(f"{path.relative_to(REPO_ROOT)}: {exc}")
            continue
        if data is None:
            violations.append(f"{path.relative_to(REPO_ROOT)}: missing YAML frontmatter")
            continue
        violations.extend(_description(data, path))
        metadata, errors = _metadata(data, path)
        violations.extend(errors)
        mapped = metadata.get("skills", "")
        names = [v.strip() for v in mapped.split(",")]
        if not mapped or not all(NAME_PATTERN.fullmatch(v) for v in names) or len(names) != len(set(names)):
            violations.append(f"{path.relative_to(REPO_ROOT)}: metadata.skills requires unique comma-separated skill IDs")
        if data.get("name") != path.name.removesuffix(".agent.md"):
            violations.append(f"{path.relative_to(REPO_ROOT)}: name must match role filename")
        allowed = {
            "name", "description", "tools", "target", "model",
            "disable-model-invocation", "user-invocable", "metadata",
        }
        if set(data) - allowed:
            violations.append(f"{path.relative_to(REPO_ROOT)}: unsupported agent frontmatter fields")
        tools = data.get("tools")
        aliases = {"read", "search", "edit", "execute", "web", "agent", "todo"}
        if not isinstance(tools, list) or not tools or not all(
            isinstance(t, str) and t in aliases for t in tools
        ):
            violations.append(f"{path.relative_to(REPO_ROOT)}: explicit supported tool aliases required")
        elif path.stem != "hardware-lead.agent" and "agent" in tools:
            violations.append(f"{path.relative_to(REPO_ROOT)}: only hardware-lead may delegate")
        if path.name.endswith("-reviewer.agent.md") and isinstance(tools, list) and any(
            not isinstance(tool, str) or tool not in {"read", "search", "web"} for tool in tools
        ):
            violations.append(f"{path.relative_to(REPO_ROOT)}: reviewer tools must be read-only")
        body = path.read_text(encoding="utf-8").split("---", 2)[-1].strip()
        if len(body.splitlines()) > 200:
            violations.append(f"{path.relative_to(REPO_ROOT)}: agent body exceeds 200 lines")
    return violations


def check_skills() -> list[str]:
    violations: list[str] = []
    directories = sorted([
        *(p for p in SKILLS_DIR.glob("*") if p.is_dir()),
        *(p for p in (PLUGIN_DIR / "skills").glob("*") if p.is_dir()),
    ])
    seen = set()
    for skill_dir in directories:
        path = skill_dir / "SKILL.md"
        if not path.exists():
            violations.append(f"{skill_dir.relative_to(REPO_ROOT)}/: missing SKILL.md")
            continue
        try:
            data = _read_frontmatter(path)
        except ValueError as exc:
            violations.append(f"{path.relative_to(REPO_ROOT)}: {exc}")
            continue
        if data is None:
            violations.append(f"{path.relative_to(REPO_ROOT)}: missing YAML frontmatter")
            continue

        name = data.get("name")
        if not name or not str(name).strip():
            violations.append(f"{path.relative_to(REPO_ROOT)}: missing/empty required 'name' field")
        else:
            name = str(name).strip()
            if name != skill_dir.name:
                violations.append(
                    f"{path.relative_to(REPO_ROOT)}: 'name: {name}' does not match "
                    f"its directory name '{skill_dir.name}'"
                )
            if not NAME_PATTERN.fullmatch(name) or len(name) > 64:
                violations.append(
                    f"{path.relative_to(REPO_ROOT)}: 'name: {name}' must be lowercase "
                    "with hyphens for spaces"
                )

        if not isinstance(data.get("name"), str):
            violations.append(f"{path.relative_to(REPO_ROOT)}: name must be a string")
        name = str(name)
        if name in seen:
            violations.append(f"{path.relative_to(REPO_ROOT)}: duplicate skill ID: {name}")
        seen.add(name)
        violations.extend(_description(data, path))
        metadata, errors = _metadata(data, path)
        violations.extend(errors)
        for key, vocabulary in (("discipline", DISCIPLINES), ("phase", PHASES), ("kind", KINDS)):
            if metadata.get(key) not in vocabulary:
                violations.append(f"{path.relative_to(REPO_ROOT)}: invalid metadata.{key}")
        portable = path.is_relative_to(PLUGIN_DIR)
        if (metadata.get("kind") == "workflow") == portable:
            violations.append(f"{path.relative_to(REPO_ROOT)}: kind does not match skill layer")
        compatibility = data.get("compatibility")
        if compatibility is not None and (
            not isinstance(compatibility, str) or not compatibility.strip() or len(compatibility) > 500
        ):
            violations.append(f"{path.relative_to(REPO_ROOT)}: invalid compatibility (maximum 500 characters)")
        if portable and metadata.get("kind") == "tool" and not compatibility:
            violations.append(f"{path.relative_to(REPO_ROOT)}: tool skill requires compatibility")

    return violations


def check_references() -> list[str]:
    violations = []
    paths = skill_paths()
    known = {p.parent.name for p in paths}
    referenced = set()
    for path in sorted(AGENTS_DIR.glob("*.agent.md")):
        try:
            data = _read_frontmatter(path) or {}
        except ValueError:
            continue
        metadata = data.get("metadata")
        if not isinstance(metadata, dict) or not isinstance(metadata.get("skills"), str):
            continue
        for name in (v.strip() for v in metadata["skills"].split(",")):
            if name not in known:
                violations.append(f"{path.relative_to(REPO_ROOT)}: undefined skill: {name}")
            referenced.add(name)
    for name in sorted(known - referenced):
        violations.append(f"orphan skill has no agent consumer: {name}")
    roles = [p.name.removesuffix(".agent.md") for p in AGENTS_DIR.glob("*.agent.md")]
    terms = [re.escape(r).replace(r"\-", r"[ -]") for r in roles]
    forbidden = re.compile(
        r"\bEvidence[ -]ID\b|\bDS-|\b(?:\.\.?/)*(?:\.github/|docs/|hardware/|validation/|requirements/|datasheets/|tools/check_)"
        + (r"|\b(?:" + "|".join(terms) + r")\b" if terms else ""),
        re.IGNORECASE,
    )
    for skill in paths:
        for path in sorted(skill.parent.rglob("*")):
            if not path.is_file() or path.suffix not in {".md", ".py", ".json", ".sh", ".yaml", ".yml"}:
                continue
            text = path.read_text(encoding="utf-8")
            if skill.is_relative_to(PLUGIN_DIR):
                # External URLs may legitimately contain /docs/ or role words.
                local = re.sub(r"https?://[^\s)>\]]+", "", text)
                if forbidden.search(local):
                    violations.append(f"{path.relative_to(REPO_ROOT)}: portable skill depends on project-specific content")
            for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", text):
                if target.startswith(("https://", "http://", "#")):
                    continue
                destination = (path.parent / target.split("#", 1)[0]).resolve()
                if not destination.is_file():
                    violations.append(f"{path.relative_to(REPO_ROOT)}: missing reference: {target}")
                elif skill.is_relative_to(PLUGIN_DIR) and not destination.is_relative_to(PLUGIN_DIR.resolve()):
                    violations.append(f"{path.relative_to(REPO_ROOT)}: reference escapes plugin: {target}")
    return violations


def check_plugin() -> list[str]:
    path = PLUGIN_DIR / "plugin.json"
    if not path.is_file():
        return ["missing hardware-maker-toolkit plugin.json"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return [f"invalid plugin manifest: {exc}"]
    if not isinstance(data, dict):
        return ["plugin manifest must be an object"]
    errors = []
    allowed = {"$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords", "extensions"}
    if set(data) - allowed or data.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        errors.append("plugin manifest has unsupported fields or schema")
    if data.get("name") != "hardware-maker-toolkit" or not isinstance(data.get("version"), str):
        errors.append("invalid plugin name/version")
    for forbidden in ("mcp.json", ".mcp.json", "hooks.json", "com.github.copilot", "agents"):
        if (PLUGIN_DIR / forbidden).exists():
            errors.append(f"unexpected plugin component: {forbidden}")
    return errors


def main() -> int:
    violations = check_agents() + check_skills() + check_references() + check_plugin()

    if violations:
        print("Agent/skill frontmatter lint FAILED:")
        for v in violations:
            print(f"  - {v}")
        print(
            "\nSee docs.github.com/en/copilot/reference/custom-agents-configuration "
            "and docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/"
            "customize-cloud-agent/add-skills for the required frontmatter, and this "
            "repo's PR #2/#3 history for why this check exists."
        )
        return 1

    agent_count = len(list(AGENTS_DIR.glob("*.agent.md"))) if AGENTS_DIR.exists() else 0
    skill_count = len(skill_paths())
    print(
        f"OK: {agent_count} agent profile(s) and {skill_count} skill(s) have valid "
        "required frontmatter."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
