"""Keep active instructions consistent; historical evolution records are not policy."""
import pathlib
import re
import tempfile
import unittest
from unittest.mock import patch

import agent_workflow
import check_agent_frontmatter as lint
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
PORTABLE = lint.PLUGIN_DIR / "skills"
EXCHANGE = PORTABLE / "ecad-mcad-exchange/SKILL.md"


def mapped_instructions():
    """Evaluate a shared procedure separately for each consumer, never a union of grants."""
    skills = {path.parent.name: path.parent for path in lint.skill_paths()}
    for path in sorted(lint.AGENTS_DIR.glob("*.agent.md")):
        profile = lint._read_frontmatter(path)
        role = profile["name"]
        grants = {tool for tool in profile["tools"] if tool.startswith("kicad/")}
        yield role, grants, path, path.read_text(encoding="utf-8").split("---", 2)[2]
        for name in profile["metadata"]["skills"].split(","):
            for part in sorted(skills[name.strip()].rglob("*")):
                text = lint.instruction_text(part)
                if text is not None:
                    yield role, grants, part, text


def clauses(text):
    """Join wrapped Markdown prose but keep separate instructions independent."""
    text = lint.URL.sub("", text).replace("`", "").replace("**", "").lower()
    for part in re.split(r"[.!?;]\s+|[。；]|\n(?=\s*(?:[-*+] |#|\d+\. |\n))|\b(?:but|then)\s+", text):
        yield " ".join(part.split())


NEGATED = re.compile(r"\b(?:not|never|cannot|don't|avoid|without|forbidden|prohibited)\b[^,;—]*$")
KICAD_OPERATION = re.compile(
    r"(?<![\w/-])(?:functions\.)?(?:kicad/([\w*-]+)|(?:kicad-|mcp__kicad__)(\w+_\w+|\*)|"
    r"(list_projects|get_project_structure|open_project|validate_project|"
    r"extract_(?:schematic|project)_netlist|analyze_schematic_connections|find_component_connections|"
    r"identify_circuit_patterns|analyze_project_circuit_patterns|analyze_bom|export_bom_csv|"
    r"run_drc_check|get_drc_history_tool|generate_(?:pcb|project)_thumbnail))(?![\w-])",
    re.ASCII,  # A Japanese particle adjacent to a tool ID is not part of that ID.
)
CALL = re.compile(
    r"\b(?:call|invoke|use|run|execute|query|probe|try|(?:check|verify) (?:with|via|using))"
    r"(?: (?:the|a|named|optional|kicad|mcp|tool|operation|directly))*[:\s]*$"
)
CALL_JA = re.compile(
    r"\s*を\s*(?:(?:実行|使用|利用)(?:する|します|して(?:ください)?)?"
    r"|呼び出(?:す|します|して(?:ください)?)|使(?:う|います|って(?:ください)?))(?=$|[\s、！])"
)


def requested_kicad_tools(text):
    requested = set()
    for clause in clauses(text):
        previous = None
        for match in KICAD_OPERATION.finditer(clause):
            before, after = clause[:match.start()], clause[match.end():]
            listed = previous is not None and re.fullmatch(
                r"[\s,/]*(?:and|or)?\s*", clause[previous:match.start()]
            )
            action = CALL.search(before)
            if (action and action.group().startswith("use")
                    and re.match(r" (?:output|result|report|log)s?\b", after)):
                action = None
            code_call = after.startswith("(") and not before.strip(" -+*")
            if NEGATED.search(before) or not (action or listed or code_call or CALL_JA.match(after)):
                previous = None
                continue
            requested.add("kicad/" + next(group for group in match.groups() if group))
            previous = match.end()
    return requested


RECORD = re.compile(
    "|".join(map(re.escape, agent_workflow.SHARED_LEDGERS))
    + r"|firmware/[^/\s]+/[^/\s]+-firmware-review\.md"
)
WRITE = re.compile(
    r"(?<![\w-])(?:write|edit|update|append|add|store|save|record|initialize|populate|log|"
    r"register(?= (?:(?:the|an?|each|new|full) )*(?:citation|evidence|entry|row|claim|source|it|them)\b)|"
    r"publish|create|extract|build the comparison table|compare candidates)\b"
    r"(?:(?: .{1,110})? (?:in|to|into|under|within|as)| [^:]{1,110}:| directly)?(?: the)?\s*$"
)
ASSIGN = re.compile(
    r"\b(?:assign|allocate|reserve|mint) (?:[\w<>-]+ ){0,4}"
    r"(?:(?:evidence|canonical|issue|eco) ids?\b|(?:ds|eco|iss|miss)-[\w<>-]+)"
    r"|\bregister (?:each as )?(?:an? )?evidence ids?\b"
    r"|\bre-?open (?:the |an? )?finding\b"
)
NOT_WRITER = re.compile(
    r"\b(?:hardware[ -]lead (?:alone |may |to |must |will |can )*(?:reserve a [\w ]+task to )?"
    r"|(?:proposal|request|recommendation) to "
    r"|(?:the|an?|proposed) )$"
)


def direct_record_writes(text):
    violations = []
    for clause in clauses(text):
        actions = list(ASSIGN.finditer(clause))
        for record in RECORD.finditer(clause):
            if action := WRITE.search(clause[:record.start()]):
                actions.append(action)
        for action in actions:
            prefix = clause[:action.start()]
            if not NEGATED.search(prefix) and not NOT_WRITER.search(prefix):
                violations.append(clause)
                break
    return violations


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

    def test_portable_netlist_decisions_require_native_endpoint_evidence(self):
        skill = PORTABLE / "kicad-cli-verification/SKILL.md"
        text = skill.read_text(encoding="utf-8")
        rows = [line.lower() for line in text.splitlines() if line.startswith("| ")]
        for case in ("missing native", "input hash", "equal counts", "unresolved"):
            with self.subTest(case=case):
                self.assertTrue(any(case in row and "blocked" in row for row in rows))
        self.assertTrue(any("no mcp" in row and "native" in row and "blocked" not in row for row in rows))
        self.assertIn("reference designator", text)
        self.assertIn("pin number", text)
        self.assertIn("read-only", text)

    def test_kicad_instructions_match_profile_grants(self):
        checked = set()
        requested = {}
        for role, grants, path, text in mapped_instructions():
            with self.subTest(role=role, path=path.relative_to(ROOT)):
                if path.parent == lint.AGENTS_DIR:
                    self.assertEqual(grants, lint.KICAD_TOOLS.get(role, set()))
                calls = requested_kicad_tools(text)
                self.assertFalse(calls - grants)
                if calls:
                    requested.setdefault(role, set()).update(calls)
                checked.add(path)
        self.assertFalse(set(lint.skill_paths()) - checked)
        self.assertEqual(requested, lint.KICAD_TOOLS)

    def test_kicad_check_distinguishes_instructions_from_tool_mentions(self):
        for directive, operation in (
            ("Call `kicad/run_drc_check`.", "run_drc_check"),
            ("Verify with\n  `kicad/get_project_structure`.", "get_project_structure"),
            ("If connected, use kicad-extract_schematic_netlist.", "extract_schematic_netlist"),
            ("Call functions.kicad-get_project_structure.", "get_project_structure"),
            ("Never call `kicad/open_project`; instead invoke `get_drc_history_tool`.", "get_drc_history_tool"),
            ("Run `export_bom_csv`.", "export_bom_csv"),
            ("Execute `kicad/new_operation`.", "new_operation"),
            ("Use `kicad/*`.", "*"),
            ("`kicad/validate_project` を実行してください。", "validate_project"),
            ("続いて`kicad/validate_project`を実行してください。", "validate_project"),
            ("`kicad/run_drc_check`を呼び出してください。", "run_drc_check"),
        ):
            with self.subTest(directive=directive):
                self.assertEqual(requested_kicad_tools(directive), {f"kicad/{operation}"})
        for line in (
            "Never run `kicad/run_drc_check` or call `open_project`.",
            "Do **not** invoke `kicad/get_project_structure`.",
            "A prior call to `kicad/extract_schematic_netlist` failed.",
            "The `kicad/run_drc_check()` example is prohibited.",
            "Use the report from `kicad/run_drc_check`, not the tool.",
            "Use the `kicad/get_project_structure` output as a reference.",
            "The `kicad/get_project_structure` query is advisory only.",
            "Run `kicad-cli sch export netlist` on a copy.",
            "`kicad/run_drc_check` は実行しないでください。",
            "`kicad/validate_project`を実行しないでください。",
            "`kicad/validate_project`を実行してはいけません。",
            "`kicad/validate_project`を呼び出すことは禁止です。",
        ):
            with self.subTest(line=line):
                self.assertEqual(requested_kicad_tools(line), set())
        self.assertEqual(
            requested_kicad_tools("Call `kicad/get_project_structure` and `kicad/run_drc_check`."),
            {"kicad/get_project_structure", "kicad/run_drc_check"},
        )

    def test_shared_portable_reference_cannot_borrow_another_consumers_grant(self):
        with tempfile.TemporaryDirectory() as temp:
            plugin = pathlib.Path(temp)
            directory = plugin / "skills/kicad-cli-verification"
            (directory / "references").mkdir(parents=True)
            (directory / "SKILL.md").write_text("Verify native reports.", encoding="utf-8")
            reference = directory / "references/run.txt"
            reference.write_text("Use `kicad/extract_schematic_netlist`.", encoding="utf-8")
            paths = [path for path in lint.skill_paths() if path.parent.name != directory.name]
            with patch.object(lint, "skill_paths", return_value=paths + [directory / "SKILL.md"]):
                violations = {role for role, grants, path, text in mapped_instructions()
                              if path == reference and requested_kicad_tools(text) - grants}
            self.assertEqual(violations, {"hardware-reviewer", "pcb-engineer"})

    def test_non_publishers_only_propose_changes_to_protected_records(self):
        for role, _, path, text in mapped_instructions():
            if role != "hardware-lead":
                with self.subTest(role=role, path=path.relative_to(ROOT)):
                    self.assertEqual(direct_record_writes(text), [])
        for path in (ROOT / ".github/copilot-instructions.md",
                     *ROOT.glob(".github/prompts/*.prompt.md"),
                     *ROOT.glob(".github/instructions/*.instructions.md"),
                     ROOT / "docs/commands/make-circuit.md"):
            with self.subTest(instruction=path.name):
                self.assertEqual(direct_record_writes(path.read_text(encoding="utf-8")), [])

    def test_record_write_check_distinguishes_ownership_and_scope(self):
        for directive in (
            "Log the change in\n`validation/change-log.md`.",
            "Append a row to `validation/open-issues.md`.",
            "Update the `validation/open-issues.md` table.",
            "Mechanical Lead may update `validation/change-log.md`.",
            "Write the report to `validation/design-review.md`.",
            "Update `requirements/traceability-matrix.md`.",
            "Register the full citation in `datasheets/evidence-log.md`.",
            "Use an ID, not a bare page number — register the full citation in `datasheets/evidence-log.md`.",
            "**Build the comparison table** in `bom/component-selection.md`.",
            "Compare candidates in `bom/component-selection.md`.",
            "Save `firmware/<board>/<board>-firmware-review.md`.",
            "Save this report as `firmware/demo/demo-firmware-review.md`.",
            "Store the verdict under `simulation/reviews/r3/review.md`.",
            "Assign an Evidence ID to each row.",
            "Assign `DS-<CATEGORY>-<NNN>` to each claim.",
        ):
            with self.subTest(directive=directive):
                self.assertTrue(direct_record_writes(directive))
        for text in (
            "Read `bom/component-selection.md` and compare the candidates.",
            "Read the record in `validation/open-issues.md`.",
            "Return proposed rows for `validation/open-issues.md` to Hardware Lead.",
            "Return a proposal to update `bom/component-selection.md`.",
            "Only Hardware Lead may update `validation/change-log.md`.",
            "Only Hardware Lead can update `bom/component-selection.md`.",
            "Hardware Lead must reserve a serial task to update `datasheets/evidence-log.md`.",
            "Do not edit `validation/design-review.md`.",
            "Update the metadata record in `datasheets/` and cite existing Evidence IDs.",
            "Record the decision in `hardware/power-architecture.md`.",
            "The register value traces to the Evidence ID in `datasheets/evidence-log.md`.",
        ):
            with self.subTest(text=text):
                self.assertEqual(direct_record_writes(text), [])

    def test_dispatch_entrypoints_use_the_same_execution_contract(self):
        paths = (
            "AGENTS.md",
            "README.md",
            ".github/copilot-instructions.md",
            ".github/agents/hardware-lead.agent.md",
            ".github/prompts/component-comparison.prompt.md",
            ".github/prompts/datasheet-extract.prompt.md",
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
