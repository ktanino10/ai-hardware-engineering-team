"""Offline checks for the installed electrical skill runtime and role boundaries."""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

from check_agent_frontmatter import _read_frontmatter


ROOT = pathlib.Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".github/skills"
LOCK = json.loads((SKILLS / "kicad-happy.lock.json").read_text(encoding="utf-8"))


class ElectronicsWorkflowTests(unittest.TestCase):
    def run_skill(self, script, *args):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(SKILLS / script), *args],
                cwd=tmp,
                env={**os.environ, "HOME": tmp, "XDG_CONFIG_HOME": tmp},
                capture_output=True,
                text=True,
                timeout=30,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_installed_entrypoints_resolve_their_sibling_runtime_imports(self):
        for script in (
            "kicad/scripts/analyze_pcb.py",
            "datasheets/scripts/plan_extraction.py",
            "spice/scripts/simulate_subcircuits.py",
            "bom/scripts/bom_manager.py",
        ):
            with self.subTest(script=script):
                self.assertIn("usage:", self.run_skill(script, "--help").lower())

    def test_schematic_runtime_emits_a_structured_evidence_schema(self):
        schema = json.loads(self.run_skill("kicad/scripts/analyze_schematic.py", "--schema"))
        self.assertEqual(schema["type"], "object")
        for field in ("inputs", "diagnostics", "findings", "trust_summary"):
            self.assertIn(field, schema["properties"])

    def test_datasheet_fixture_reaches_voltage_checks_and_preserves_unknowns(self):
        self.run_skill("datasheets/scripts/_smoke_v14_roundtrip.py")

    def test_review_tool_boundary_and_verifier_handoff_are_distinct(self):
        reviewer = _read_frontmatter(ROOT / ".github/agents/hardware-reviewer.agent.md")
        self.assertEqual(set(reviewer["tools"]), {"read", "search", "web"})
        verifier_path = ROOT / ".github/agents/circuit-verification-engineer.agent.md"
        verifier = _read_frontmatter(verifier_path)
        lead = _read_frontmatter(ROOT / ".github/agents/hardware-lead.agent.md")
        self.assertIn(verifier["name"], lead["delegates_to"])
        self.assertIn("execute", verifier["tools"])
        self.assertEqual(verifier["handoff_to"], reviewer["name"])

    def test_pinned_skill_provenance_and_local_reference_links_resolve(self):
        self.assertTrue((SKILLS / LOCK["license_file"]).is_file())
        for name in LOCK["skills"]:
            path = SKILLS / name / "SKILL.md"
            with self.subTest(skill=name):
                metadata = _read_frontmatter(path)["metadata"]
                self.assertEqual(metadata["github-repo"], LOCK["repository"])
                self.assertEqual(metadata["github-pinned"], LOCK["revision"])
                self.assertTrue((path.parent / "UPSTREAM.md").is_file())
                for target in re.findall(
                    r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")
                ):
                    self.assertTrue((path.parent / target).is_file(), target)

    def test_active_skill_consumers_do_not_point_to_removed_procedures(self):
        paths = list((ROOT / ".github/agents").glob("*.md"))
        paths += list((ROOT / ".github/prompts").glob("*.md"))
        paths += list(SKILLS.glob("*/SKILL.md"))
        paths += [ROOT / "docs/architecture.md", ROOT / "docs/workflow.md"]
        for path in paths:
            for target in re.findall(
                r"\.github/skills/[a-z0-9-]+/SKILL\.md",
                path.read_text(encoding="utf-8"),
            ):
                with self.subTest(consumer=str(path.relative_to(ROOT)), target=target):
                    self.assertTrue((ROOT / target).is_file(), target)


if __name__ == "__main__":
    unittest.main()
