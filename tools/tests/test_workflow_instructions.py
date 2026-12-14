"""Keep active instructions consistent; historical evolution records are not policy."""
import pathlib
import re
import unittest

import agent_workflow
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
PORTABLE = ROOT / "plugins/hardware-maker-toolkit/skills"
EXCHANGE = PORTABLE / "ecad-mcad-exchange/SKILL.md"


class WorkflowInstructionTests(unittest.TestCase):
    def test_exchange_entry_routes_cover_each_constraint_pair_once(self):
        _, header, body = EXCHANGE.read_text(encoding="utf-8").split("---", 2)
        description = yaml.safe_load(header)["description"]
        for trigger in ("enclosure-first", "PCB-first", "筐体先行", "PCB先行", "基板寸法確定", "未確定"):
            self.assertIn(trigger.lower(), description.lower())
        planning, separator, verification = body.partition("## Later STEP verification")
        self.assertTrue(separator)
        self.assertIn("kicad-cli pcb export step", verification)
        self.assertNotIn("kicad-cli", planning)
        rows = re.findall(r"^\| (Yes|No) \| (Yes|No) \| ([^|]+) \| ([^|]+) \|$", planning, re.M)
        self.assertEqual(len(rows), 4)
        decisions = {(case, pcb): (route, outcome) for case, pcb, route, outcome in rows}
        for inputs, route, output in (
            (("Yes", "No"), "Enclosure-first", "keep-outs"),
            (("No", "Yes"), "PCB-first", "internal dimensions"),
            (("No", "No"), "Compare A and B", "approval"),
            (("Yes", "Yes"), "Check both", "hold"),
        ):
            with self.subTest(enclosure_fixed=inputs[0], pcb_fixed=inputs[1]):
                name, handoff = decisions[inputs]
                self.assertIn(route, name)
                self.assertIn(output, handoff.lower())
        fixed = decisions["Yes", "Yes"][1].lower()
        self.assertRegex(fixed, r"(?:substitut|replac)\w* .*product")
        self.assertRegex(fixed, r"constraint.*impact.*owner.*explicit approval")

    def test_exchange_is_the_only_route_table_and_consumers_link_to_it(self):
        workflows = ROOT / ".github/skills"
        owners = []
        for tree in (workflows, PORTABLE):
            for path in tree.rglob("*.md"):
                text = path.read_text(encoding="utf-8")
                if re.search(r"(?im)^\|[^|\n]*enclosure fixed[^|\n]*\|[^|\n]*PCB outline fixed", text):
                    owners.append(path)
        self.assertEqual(owners, [EXCHANGE])
        for path in (workflows / "requirements-engineering/SKILL.md",
                     workflows / "enclosure-design/SKILL.md", workflows / "pcb-layout/SKILL.md",
                     PORTABLE / "parametric-cad-modeling/SKILL.md", PORTABLE / "pcb-routing-guidelines/SKILL.md"):
            with self.subTest(path=path):
                links = re.findall(r"\]\(([^)]+ecad-mcad-exchange/SKILL\.md)\)", path.read_text(encoding="utf-8"))
                self.assertEqual([(path.parent / link).resolve() for link in links], [EXCHANGE])

    def test_physical_planning_hands_off_one_record_without_resetting_fixed_inputs(self):
        for role in ("hardware-lead", "mechanical-lead", "pcb-engineer"):
            with self.subTest(role=role):
                text = (ROOT / f".github/agents/{role}.agent.md").read_text(encoding="utf-8")
                meta = yaml.safe_load(text.split("---", 2)[1])["metadata"]
                self.assertIn("ecad-mcad-exchange", meta["skills"].split(","))
                self.assertIn("hardware/mechanical-interface.md", text)
        stale = re.compile(r"electronics already defined by|from a populated `hardware/mechanical-interface.md`"
                           r"|fix the enclosure's overall envelope first|decide and justify board outline", re.I)
        for name in (".github/skills/enclosure-design/SKILL.md", ".github/agents/mechanical-lead.agent.md",
                     ".github/skills/pcb-layout/references/procedure.md", ".github/agents/pcb-engineer.agent.md"):
            with self.subTest(path=name):
                self.assertIsNone(stale.search(" ".join((ROOT / name).read_text(encoding="utf-8").split())))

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
