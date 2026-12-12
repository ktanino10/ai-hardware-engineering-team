"""Classification, portable boundaries and deterministic generated catalogs."""
import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

import check_agent_frontmatter as lint
import generate_skills_catalog as catalog


class SkillWorkflowCatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.plugin = self.root / "plugins/hardware-maker-toolkit"
        self.skills = self.root / ".github/skills"
        self.agents = self.root / ".github/agents"
        for key, value in (
            ("REPO_ROOT", self.root), ("PLUGIN_DIR", self.plugin),
            ("SKILLS_DIR", self.skills), ("AGENTS_DIR", self.agents),
        ):
            patcher = patch.object(lint, key, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.file("docs/.keep", "")
        self.file("plugins/hardware-maker-toolkit/plugin.json", json.dumps({
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": "hardware-maker-toolkit", "version": "2.0.0",
        }))
        self.skill("local-workflow", "workflow")
        self.skill("portable-check", "tool")
        self.agent()

    def file(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def skill(self, name, kind, extra="", discipline="electrical", phase="verification"):
        base = ".github/skills" if kind == "workflow" else "plugins/hardware-maker-toolkit/skills"
        return self.file(f"{base}/{name}/SKILL.md", f"""---
name: {name}
description: "Verify the input. 日本語: 入力を検証。"
compatibility: Test runtime 1.0.
metadata:
  discipline: {discipline}
  phase: {phase}
  kind: {kind}
---

{extra}
""")

    def agent(self, mapped="local-workflow,portable-check", tools='["read", "search", "web"]', body="Independent review."):
        return self.file(".github/agents/hardware-reviewer.agent.md", f"""---
name: hardware-reviewer
description: "Review actual inputs. 日本語: 独立レビュー。"
tools: {tools}
metadata:
  skills: "{mapped}"
---

{body}
""")

    def all_errors(self):
        return lint.check_agents() + lint.check_skills() + lint.check_references() + lint.check_plugin()

    def test_valid_inventory_is_deterministic_and_bilingual(self):
        self.assertEqual(self.all_errors(), [])
        for language in ("en", "ja"):
            text = catalog.render(language)
            self.assertEqual(text, catalog.render(language))
            for name in ("local-workflow", "portable-check"):
                self.assertIn(f"[`{name}`]", text)
            self.assertIn("hardware-reviewer", text)

    def test_metadata_vocabulary_type_and_layer_are_rejected(self):
        path = self.skill("portable-check", "tool", discipline="unknown")
        self.assertIn("invalid metadata.discipline", "\n".join(lint.check_skills()))
        path.write_text(path.read_text().replace("discipline: unknown", "discipline: [electrical]"))
        self.assertIn("string map", "\n".join(lint.check_skills()))
        self.skill("portable-check", "tool")
        path.write_text(path.read_text().replace("kind: tool", "kind: workflow"))
        self.assertIn("kind does not match", "\n".join(lint.check_skills()))

    def test_reverse_dependencies_and_escaping_links_are_rejected(self):
        path = self.skill("portable-check", "tool", "Uses DS-PWR-001 and Hardware Reviewer.")
        self.assertIn("project-specific", "\n".join(lint.check_references()))
        path.write_text(path.read_text().replace("Uses DS-PWR-001 and Hardware Reviewer.",
                       "[local](../../../../.github/skills/local-workflow/SKILL.md)"))
        self.assertIn("escapes plugin", "\n".join(lint.check_references()))
        self.skill("portable-check", "tool", "[official](https://example.org/docs/Hardware-Reviewer)")
        self.assertEqual(lint.check_references(), [])

    def test_unknown_and_orphan_skill_consumers_are_rejected(self):
        self.agent("unknown")
        errors = "\n".join(lint.check_references())
        self.assertIn("undefined skill", errors)
        self.assertIn("orphan skill", errors)
        self.agent("portable-check,portable-check")
        self.assertIn("unique comma-separated", "\n".join(lint.check_agents()))

    def test_reviewer_edit_execute_and_delegation_are_rejected(self):
        self.agent(tools='["read", "edit", "execute", "agent"]')
        errors = "\n".join(lint.check_agents())
        self.assertIn("only hardware-lead", errors)
        self.assertIn("read-only", errors)

    def test_malformed_reviewer_tools_report_errors_without_crashing(self):
        self.agent(tools='["read", {"edit": true}]')
        errors = "\n".join(lint.check_agents())
        self.assertIn("supported tool aliases", errors)
        self.assertIn("read-only", errors)

    def test_numeric_project_evidence_identifier_is_not_portable(self):
        self.skill("portable-check", "tool", "Uses DS-123.")
        self.assertIn("project-specific", "\n".join(lint.check_references()))

    def test_description_compatibility_and_body_limits(self):
        path = self.agent(body="\n".join("content" for _ in range(201)))
        self.assertIn("exceeds 200", "\n".join(lint.check_agents()))
        path.write_text(path.read_text().replace("Review actual inputs. 日本語: 独立レビュー。", "x" * 1025))
        self.assertIn("1024", "\n".join(lint.check_agents()))
        path = self.skill("portable-check", "tool")
        path.write_text(path.read_text().replace("compatibility: Test runtime 1.0.", "compatibility: " + "x" * 501))
        self.assertIn("500", "\n".join(lint.check_skills()))

    def test_catalog_check_detects_missing_and_stale_files_without_writing(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(catalog.main(["--check"]), 1)
            self.assertEqual(catalog.main([]), 0)
            self.assertEqual(catalog.main(["--check"]), 0)
            path = self.root / "docs/skills-catalog.ja.md"
            path.write_text("stale")
            self.assertEqual(catalog.main(["--check"]), 1)
            self.assertEqual(path.read_text(), "stale")

    def test_manifest_rejects_mcp_and_unknown_components(self):
        self.file("plugins/hardware-maker-toolkit/mcp.json", "{}")
        self.assertIn("unexpected plugin component", "\n".join(lint.check_plugin()))


if __name__ == "__main__":
    unittest.main()
