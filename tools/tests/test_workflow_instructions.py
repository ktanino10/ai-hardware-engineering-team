"""Keep active instructions consistent; historical evolution records are not policy."""
import pathlib
import re
import unittest

import agent_workflow
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]


class WorkflowInstructionTests(unittest.TestCase):
    def test_firmware_handoffs_require_the_existing_independent_reviewer(self):
        paths = (
            ".github/agents/firmware-engineer.agent.md",
            ".github/instructions/firmware.instructions.md",
            ".github/skills/firmware-bringup/SKILL.md",
            "docs/workflow.md",
        )
        stale = re.compile(
            r"(?:no independent firmware reviewer (?:agent )?exists yet"
            r"|until a firmware reviewer role exists|stands in for independent review)",
            re.IGNORECASE,
        )
        for name in paths:
            with self.subTest(path=name):
                text = " ".join((ROOT / name).read_text(encoding="utf-8").split())
                self.assertIsNone(stale.search(text))
                self.assertRegex(text, r"(?i)firmware[ -]reviewer")

    def test_independent_role_and_scoped_record_still_exist(self):
        text = (ROOT / ".github/agents/firmware-reviewer.agent.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("firmware-review", text)
        self.assertIn("firmware/<board>/<board>-firmware-review.md", text)
        self.assertIn("first", text.lower())

    def test_review_entrypoints_require_read_only_evidence_handoffs(self):
        for discipline in ("hardware", "mechanical", "firmware", "simulation"):
            profile = ROOT / f".github/agents/{discipline}-reviewer.agent.md"
            skill = ROOT / f".github/skills/{discipline}-review"
            with self.subTest(discipline=discipline):
                data = yaml.safe_load(profile.read_text(encoding="utf-8").split("---", 2)[1])
                self.assertLessEqual(set(data["tools"]), {"read", "search", "web"})
            for path in (profile, skill / "SKILL.md"):
                with self.subTest(path=path):
                    text = path.read_text(encoding="utf-8")
                    self.assertIn("docs/work-execution.md", text)
                    self.assertIn("BLOCKED", text)
                    self.assertIn("Hardware Lead", text)
                    self.assertIn("read-only", text)

    def test_active_review_procedures_do_not_require_reviewer_execution_or_writes(self):
        stale = re.compile(
            r"independently re-?run DRC yourself|independently rebuild the firmware|"
            r"run the manifest checker|run it yourself|independently re-render/re-measure|"
            r"re-run representative trajectories|run tests plus representative|decode/play the video|"
            r"record every finding in|save the cycle report|store `simulation/reviews/",
            re.IGNORECASE,
        )
        paths = [*(ROOT / ".github/agents").glob("*-reviewer.agent.md"),
                 *(ROOT / ".github/skills").glob("*-review/**/*.md"),
                 ROOT / ".github/prompts/independent-review.prompt.md"]
        for path in paths:
            with self.subTest(path=path):
                self.assertIsNone(stale.search(" ".join(path.read_text(encoding="utf-8").split())))

    def test_kicad_instructions_match_profile_grants(self):
        for path in (ROOT / ".github/agents").glob("*.agent.md"):
            data, body = path.read_text(encoding="utf-8").split("---", 2)[1:]
            profile = yaml.safe_load(data)
            for name in profile["metadata"]["skills"].split(","):
                skill = ROOT / ".github/skills" / name.strip()
                for part in skill.rglob("*.md"):
                    body += "\n" + part.read_text(encoding="utf-8")
            with self.subTest(role=profile["name"]):
                grants = {t for t in profile["tools"] if t.startswith("kicad/")}
                self.assertEqual(set(re.findall(r"`(kicad/[\w*]+)`", body)), grants)
                self.assertNotRegex(body, r"`(?:run_drc_check|extract_project_netlist|validate_project|"
                                          r"generate_(?:pcb|project)_thumbnail|analyze_bom|"
                                          r"extract_schematic_netlist|identify_circuit_patterns)`")

    def test_dispatch_entrypoints_use_the_same_execution_contract(self):
        paths = (
            "AGENTS.md",
            "README.md",
            ".github/copilot-instructions.md",
            ".github/agents/hardware-lead.agent.md",
            ".github/prompts/independent-review.prompt.md",
            "docs/architecture.md",
            "docs/workflow.md",
            "docs/commands/make-circuit.md",
        )
        for name in paths:
            with self.subTest(path=name):
                self.assertIn("work-execution.md", (ROOT / name).read_text(encoding="utf-8"))

    def test_documented_publisher_scopes_match_the_guard(self):
        text = (ROOT / "docs/work-execution.md").read_text(encoding="utf-8")
        for name in agent_workflow.SHARED_LEDGERS:
            with self.subTest(path=name):
                self.assertIn(f"`{name}`", text)

    def test_common_role_index_preserves_every_existing_specialist(self):
        text = (ROOT / ".github/copilot-instructions.md").read_text(encoding="utf-8")
        for path in (ROOT / ".github/agents").glob("*.agent.md"):
            role = path.name.removesuffix(".agent.md")
            with self.subTest(role=role):
                self.assertIn(f"| `{role}` |", text)

    def test_onboarding_links_resolve_without_duplicate_policy_files(self):
        paths = ("AGENTS.md", "README.md", ".github/copilot-instructions.md")
        for name in paths:
            path = ROOT / name
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "#")):
                    continue
                with self.subTest(page=name, target=target):
                    self.assertTrue((path.parent / target.split("#", 1)[0]).exists())
        policy = (ROOT / ".github/copilot-instructions.md").read_text(encoding="utf-8")
        self.assertIn("## Maintenance matrix", policy)

    def test_documented_workflow_commands_match_the_existing_ci(self):
        workflow = yaml.safe_load(
            (ROOT / ".github/workflows/agent-frontmatter-lint.yml").read_text(encoding="utf-8")
        )
        job = workflow["jobs"]["frontmatter-lint"]
        guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        runs = {step["run"] for step in job["steps"] if "run" in step}
        for command in (
            "python3 tools/check_agent_frontmatter.py",
            "python3 -m unittest discover -s tools/tests -p 'test_*workflow*.py'",
        ):
            self.assertIn(command, runs)
            self.assertIn(command, guide)
        self.assertEqual(job["name"], "Check agent/skill frontmatter")
        self.assertEqual(workflow["permissions"], {"contents": "read"})


if __name__ == "__main__":
    unittest.main()
