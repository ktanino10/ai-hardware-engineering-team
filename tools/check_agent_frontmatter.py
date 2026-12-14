#!/usr/bin/env python3
"""CI lint for agent profiles, project workflows and the portable plugin.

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

import json
import pathlib
import re
import sys
import unicodedata
from urllib.parse import unquote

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
READ_ONLY = {"read", "search", "web"}
KICAD_TOOLS = {
    "circuit-engineer": {"kicad/extract_schematic_netlist"},
    "mechanical-lead": {"kicad/get_project_structure"},
}
SKILL_FIELDS = {"name", "description", "metadata", "compatibility", "license", "allowed-tools"}
JAPANESE_TERM = re.compile(r"[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]{2,}")
KANA = re.compile(r"[\u3041-\u3096\u30a1-\u30fa]")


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


def instruction_text(path: pathlib.Path) -> str | None:
    """Read regular UTF-8 text, excluding bundled binary assets and symlinks."""
    if path.is_symlink() or not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None
    return None if "\0" in text else text


def _description(data: dict, path: pathlib.Path) -> list[str]:
    value = data.get("description")
    label = str(path.relative_to(REPO_ROOT))
    if not isinstance(value, str) or not value.strip() or len(value) > 1024:
        return [f"{label}: description must be a nonempty string of at most 1024 characters"]
    # Unmarked Han text alone is not evidence of a Japanese trigger.
    marked = re.split(r"日本語\s*[:：]", value, maxsplit=1)
    if len(marked) == 2 and JAPANESE_TERM.search(marked[1]):
        return []
    if any(KANA.search(word) for word in JAPANESE_TERM.findall(value)):
        return []
    return [f"{label}: description requires Japanese trigger words with kana or a 日本語: label"]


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
        role = path.name.removesuffix(".agent.md")
        if data.get("name") != role:
            violations.append(f"{path.relative_to(REPO_ROOT)}: name must match role filename")
        allowed = {
            "name", "description", "tools", "target", "model",
            "disable-model-invocation", "user-invocable", "metadata",
        }
        if set(data) - allowed:
            violations.append(f"{path.relative_to(REPO_ROOT)}: unsupported agent frontmatter fields")
        tools = data.get("tools")
        aliases = READ_ONLY | {"edit", "execute"} | KICAD_TOOLS.get(role, set())
        if role == "hardware-lead":
            aliases.update({"agent", "todo"})
        if not isinstance(tools, list) or not tools or not all(
            isinstance(t, str) and t in aliases for t in tools
        ) or len(set(tools)) != len(tools):
            violations.append(f"{path.relative_to(REPO_ROOT)}: explicit supported tool aliases or named role grants required")
        if role != "hardware-lead" and isinstance(tools, list) and "agent" in tools:
            violations.append(f"{path.relative_to(REPO_ROOT)}: only hardware-lead may delegate")
        if role.endswith("-reviewer") and isinstance(tools, list) and any(
            not isinstance(tool, str) or tool not in READ_ONLY for tool in tools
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

        unknown = set(data) - SKILL_FIELDS
        if unknown:
            violations.append(f"{path.relative_to(REPO_ROOT)}: unsupported skill frontmatter fields: "
                              + ", ".join(sorted(map(str, unknown))))
        if "allowed-tools" in data:
            violations.append(f"{path.relative_to(REPO_ROOT)}: project policy forbids experimental allowed-tools")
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


PROJECT_DIRS = (".github", "bom", "datasheets", "docs", "requirements", "tools", "validation", "visualization")
DISCIPLINE_DIRS = ("firmware", "hardware", "simulation")
ROOT_PATHS = (*PROJECT_DIRS, *DISCIPLINE_DIRS, "plugins", "AGENTS.md", "AGENTS.ja.md")
URL = re.compile(r"""(?:https?|ftp)://[^\s<>"'`\]]+""", re.IGNORECASE)
LINK = re.compile(
    r"(?:\[[^\]\n]*\]\(\s*|^ {0,3}\[([^\]\n]+)\]:\s*)"
    r"(?:<([^>\n]+)>|((?:[^\s()\\]|\\.|\([^()\n]*\))+))",
    re.MULTILINE,
)


def _project_terms(roles: list[str], workflows: list[str]) -> re.Pattern:
    # A role can be written as a display name. Plain phrases such as
    # "PCB layout" are not references to the corresponding workflow ID.
    terms = [re.escape(name).replace(r"\-", r"[\s._-]*") for name in roles]
    terms.extend(re.escape(name).replace(r"\-", r"[._-]?") for name in workflows)
    terms.extend("`" + re.escape(name).replace(r"\-", r"[ \t]+") + "`" for name in workflows)
    names = "|".join(terms)
    directories = "|".join(map(re.escape, PROJECT_DIRS))
    disciplines = "|".join(DISCIPLINE_DIRS)
    return re.compile(
        rf"(?<![\w-])(?:(?:{directories})/|agents(?:\.ja)?\.md\b|evidence[ _-]+ids?\b"
        r"|(?:REQ|ISS|MISS|ECO|DS)(?:-[a-z0-9]+)*-\d+\b|SIM-R\d+[a-z]*\b"
        # Bare word pairs like "firmware/debug" are not necessarily paths.
        rf"|(?:{disciplines})/(?=$|[^\w-]|[\w-]+(?:/|\.\w|[`'\"])))"
        + (rf"|(?<![\w-])(?:{names})(?![\w-])" if names else ""),
        re.IGNORECASE | re.MULTILINE | re.ASCII,
    )


def _literal_path(value: str) -> bool:
    if re.search(r"[\s<>{}*?$|]|\.\.\.|://", value):
        return False
    return (value.startswith(("./", "../", "references/", "scripts/", "assets/"))
            or ("/" in value and value.partition("/")[0] in ROOT_PATHS)
            or value.partition("#")[0].endswith(".md"))


def _check_links(path: pathlib.Path, text: str, portable: bool) -> list[str]:
    label = path.relative_to(REPO_ROOT)
    errors = []
    targets = set()
    definitions = set()
    for match in LINK.finditer(text):
        key, angle, bare = match.groups()
        if key:
            definitions.add(key.casefold())
        targets.add((angle or bare, path.parent))
    for caption, key in re.findall(r"(?<![a-zA-Z0-9_])\[([^\]\n]+)\]\[([^\]\n]*)\]", text):
        if (key or caption).casefold() not in definitions:
            errors.append(f"{label}: undefined reference label: {key or caption}")

    # Markdown links are file-relative. Project instructions also quote
    # canonical repository-relative paths in inline code.
    for span in re.finditer(r"`([^`\n]+)`", text):
        value = span.group(1)
        if text.startswith(("](", "]["), span.end()) or not _literal_path(value):
            continue
        rooted = value.partition("/")[0].partition("#")[0] in ROOT_PATHS
        targets.add((value, REPO_ROOT if rooted and not portable else path.parent))
    for target, base in sorted(targets):
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", target, re.IGNORECASE):
            continue
        name = unquote(re.split(r"[?#]", target, maxsplit=1)[0])
        if not name:
            continue
        destination = (base / name).resolve()
        if portable and not destination.is_relative_to(PLUGIN_DIR.resolve()):
            errors.append(f"{label}: reference escapes plugin: {target}")
        elif not destination.is_relative_to(REPO_ROOT.resolve()) or not (
            destination.is_file() or (name.endswith("/") and destination.is_dir())
        ):
            errors.append(f"{label}: missing reference: {target}")
    return errors


def check_references() -> list[str]:
    violations = []
    paths = skill_paths()
    known = {p.parent.name for p in paths}
    referenced = set()
    agents = sorted(AGENTS_DIR.glob("*.agent.md"))
    roles = {p.name.removesuffix(".agent.md") for p in agents}
    for path in agents:
        try:
            data = _read_frontmatter(path) or {}
        except ValueError:
            continue
        metadata = data.get("metadata")
        if not isinstance(metadata, dict) or not isinstance(metadata.get("skills"), str):
            continue
        display = metadata.get("role")
        if isinstance(display, str):
            words = display.partition("/")[0].split()
            if len(words) > 1:
                roles.add("-".join(words).lower())
        for name in (v.strip() for v in metadata["skills"].split(",")):
            if name not in known:
                violations.append(f"{path.relative_to(REPO_ROOT)}: undefined skill: {name}")
            referenced.add(name)
    for name in sorted(known - referenced):
        violations.append(f"orphan skill has no agent consumer: {name}")
    forbidden = _project_terms(
        sorted(roles),
        [p.parent.name for p in paths if p.is_relative_to(SKILLS_DIR)],
    )
    for path in [*agents, *sorted(SKILLS_DIR.rglob("*")), *sorted(PLUGIN_DIR.rglob("*"))]:
        if path.is_symlink():
            violations.append(f"{path.relative_to(REPO_ROOT)}: unexpected symlink in instructions")
            continue
        text = instruction_text(path)
        if text is None:
            continue
        portable = path.is_relative_to(PLUGIN_DIR)
        if portable:
            local = unicodedata.normalize("NFKC", URL.sub("", text)).replace("\\", "/")
            local = re.sub(r"[\u2010-\u2015]", "-", local)
            match = forbidden.search(local)
            if match:
                violations.append(f"{path.relative_to(REPO_ROOT)}: portable plugin depends on "
                                  f"project-specific content: {match.group()}")
        violations.extend(_check_links(path, text, portable))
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
