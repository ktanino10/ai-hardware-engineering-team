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

    def agent(self, mapped="local-workflow,portable-check", tools='["read", "search", "web"]',
              body="Independent review.", role="hardware-reviewer"):
        return self.file(f".github/agents/{role}.agent.md", f"""---
name: {role}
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

    def test_portability_includes_plugin_root_and_bundled_text_of_any_extension(self):
        for filename, text in (
            ("README.md", "See .github/skills/"),
            ("notes.txt", "Ask Hardware_Reviewer."),
            ("scripts/check.FCMacro", "owner = 'HardwareReviewer'"),
            ("skills/portable-check/references/input", "Load local-workflow"),
            ("skills/portable-check/example.txt", "See `Local_Workflow`."),
            ("skills/portable-check/snippet.md", "Use the `Local Workflow` skill."),
            ("skills/portable-check/helper.py", "from pathlib import Path\np = Path('AGENTS.md')"),
        ):
            with self.subTest(filename=filename):
                path = self.file(f"plugins/hardware-maker-toolkit/{filename}", text)
                errors = "\n".join(lint.check_references())
                self.assertIn(filename, errors)
                self.assertIn("project-specific", errors)
                path.unlink()

    def test_project_paths_and_record_namespaces_are_not_portable(self):
        for token in (".github/agents", "firmware/board/main.c", "simulation/", "bom/items.csv",
                      "tools/build.py", "tools/verify", "firmware/,", "AGENTS.ja.md",
                      "REQ-405", "ISS-001", "MISS-034",
                      "ECO-007", "DS-IC-001", "SIM-R2a-001", "Evidence IDs", "REQ-004を参照"):
            with self.subTest(token=token):
                self.skill("portable-check", "tool", f"Read {token}")
                self.assertIn("project-specific", "\n".join(lint.check_references()))

    def test_role_display_name_is_detected_without_banning_generic_job_words(self):
        path = self.agent(role="hardware-lead")
        path.write_text(path.read_text().replace("metadata:", "metadata:\n  role: Hardware Engineering Lead / Orchestrator"))
        self.skill("portable-check", "tool", "Ask Hardware Engineering Lead.")
        self.assertIn("project-specific", "\n".join(lint.check_references()))
        self.skill("portable-check", "tool", "The lead and reviewer check hardware/software.")
        self.assertEqual(lint.check_references(), [])

    def test_external_urls_examples_and_generic_language_are_portable(self):
        self.skill("pcb-layout", "workflow")
        self.agent(mapped="local-workflow,portable-check,pcb-layout")
        self.skill("portable-check", "tool", """
PCB layout review, local workflow, firmware/debug and hardware/software tools.
Use `pcb-layout-review`, `input.kicad_sch`, `out/<name>.csv` or `*.md`.
[reference](https://example.org/.github/tools/REQ-001 "API")
[API]: https://example.org/docs/HardwareReviewer/local-workflow
See `https://example.org/firmware/bom/AGENTS.md`.
""")
        (self.plugin / "image.bin").write_bytes(b"\xff\x00")
        self.file("plugins/hardware-maker-toolkit/parse.py", "value = records[key][index]")
        self.assertEqual(self.all_errors(), [])

    def test_links_and_literal_paths_in_skills_and_agent_bodies(self):
        for link in ('[procedure](references/gone.md "details")',
                     "[procedure][ref]\n\n[ref]: <references/gone.md> 'details'",
                     "`references/gone.md`", "`../gone.md`"):
            with self.subTest(link=link):
                self.skill("local-workflow", "workflow", link)
                self.assertIn("missing reference", "\n".join(lint.check_references()))
        self.skill("local-workflow", "workflow")
        for body in ("Read `.github/skills/local-workflow/references/gone.md`",
                     "[record](../../docs/gone.md#part 'title')", "`tools/gone.py`"):
            with self.subTest(body=body):
                self.agent(body=body)
                errors = "\n".join(lint.check_references())
                self.assertIn("hardware-reviewer.agent.md: missing reference", errors)
        self.agent(body="See [procedure][missing].")
        self.assertIn("undefined reference label", "\n".join(lint.check_references()))
        self.agent(body="See [`guide.md`](../skills/local-workflow/SKILL.md), then `tools/gone.py`.")
        self.assertIn("missing reference: tools/gone.py", "\n".join(lint.check_references()))
        self.agent(body="Read `.github/skills/local-workflow/SKILL.md` and `docs/<board>.md`.")
        self.file(".github/skills/local-workflow/references/use case.md", "# Use")
        self.skill("local-workflow", "workflow", """
[read][Ref]
[ref]: <references/use case.md> "title"
[also](references/use%20case.md#use 'example')
""")
        self.assertEqual(self.all_errors(), [])

    def test_plugin_links_cannot_cross_the_boundary_even_if_the_file_exists(self):
        self.file("private.md", "not in the plugin")
        for link in ('[outside](../../private.md "details")', "[x][doc]\n[doc]: ../../private.md",
                     "`../../private.md`", "[x](%2E%2E/%2E%2E/private.md)"):
            with self.subTest(link=link):
                self.file("plugins/hardware-maker-toolkit/README.md", link)
                self.assertIn("escapes plugin", "\n".join(lint.check_references()))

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

    def test_kicad_grants_are_role_specific_not_server_wide(self):
        structure = "kicad/get_project_structure"
        netlist = "kicad/extract_schematic_netlist"
        for role, tool in (("mechanical-lead", structure), ("circuit-engineer", netlist)):
            with self.subTest(role=role):
                self.agent(role=role, tools=json.dumps(["read", tool]))
                self.assertEqual(lint.check_agents(), [])
        for role, tool in (("hardware-reviewer", netlist), ("hardware-lead", structure),
                           ("mechanical-lead", netlist), ("pcb-engineer", structure),
                           ("circuit-engineer", structure)):
            with self.subTest(role=role, tool=tool):
                path = self.agent(role=role, tools=json.dumps(["read", tool]))
                self.assertTrue(lint.check_agents())
                path.unlink()
        for tool in ("*", "kicad/*", "other/extract_schematic_netlist", "kicad/open_project",
                     "kicad/export_bom_csv", "kicad/run_drc_check", "kicad/generate_pcb_thumbnail",
                     "kicad/get_drc_history_tool", "kicad/unknown", "todo"):
            with self.subTest(tool=tool):
                self.agent(role="circuit-engineer", tools=json.dumps(["read", tool]))
                self.assertTrue(lint.check_agents())

    def test_japanese_trigger_requires_kana_or_marked_japanese_terms(self):
        for trigger in ("電", "日本語:", "日本語: 電", "・。", "电路设计和测试", "中文说明 日本語:"):
            with self.subTest(trigger=trigger):
                path = self.agent()
                path.write_text(path.read_text().replace("日本語: 独立レビュー。", trigger))
                self.assertIn("Japanese trigger", "\n".join(lint.check_agents()))
                path = self.skill("portable-check", "tool")
                path.write_text(path.read_text().replace("日本語: 入力を検証。", trigger))
                self.assertIn("Japanese trigger", "\n".join(lint.check_skills()))
        for trigger in ("入力を検証", "日本語: 回路設計", "日本語：基板"):
            with self.subTest(trigger=trigger):
                path = self.agent()
                path.write_text(path.read_text().replace("日本語: 独立レビュー。", trigger))
                self.assertEqual(lint.check_agents(), [])

    def test_skill_frontmatter_rejects_misspelled_or_agent_only_keys(self):
        for field in ("compatiblity: typo", "tools: ['execute']"):
            with self.subTest(field=field):
                path = self.skill("local-workflow", "workflow")
                path.write_text(path.read_text().replace("metadata:", f"{field}\nmetadata:"))
                self.assertIn("unsupported skill frontmatter", "\n".join(lint.check_skills()))
        path = self.skill("portable-check", "tool")
        path.write_text(path.read_text().replace("metadata:", "allowed-tools: Bash\nmetadata:"))
        self.assertIn("project policy", "\n".join(lint.check_skills()))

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
