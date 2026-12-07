---
name: spice
description: Execute bounded electrical SPICE experiments from KiCad analysis using explicit models, conditions and acceptance thresholds. Use for analog circuit simulation, not rigid-body simulation, PCB routing or hardware safety approval.
metadata:
  github-path: skills/spice
  github-pinned: 6b9767e19979cdef91631573753b1547efdbeab9
  github-ref: 6b9767e19979cdef91631573753b1547efdbeab9
  github-repo: https://github.com/aklofas/kicad-happy
  github-repo-id: "1176559390"
  github-tree-sha: 2a5df0cd7c121ac69cc1a139ecc80e96fad8d809
---

# Circuit simulation evidence

Circuit Verification Engineer executes the experiment; Hardware Reviewer
judges it. The existing Simulation Engineer/Reviewer pair still owns only
the separately scoped rigid-body workflow.

Use the [upstream command/model reference](UPSTREAM.md) selectively. Its
generic models, assumed tolerances and optional-tool defaults do not override
the repository's source evidence, `UNKNOWN` handling or human gates.

## Before execution

- Freeze the source circuit, model files, model licenses and input hashes.
  Define the test question, operating point, temperature/load, corners,
  expected value/range and tolerance before seeing the result.
- Verify an actual ngspice, LTspice or Xyce executable/version on the host.
  Do not install a simulator globally as an implicit side effect.
  If simulation was required but unavailable, report `BLOCKED`; otherwise
  report `NOT_RUN` with the limitation, not a successful simulation.
- Verify model pin mapping and fidelity against the exact part. Label ideal,
  generic or behavioral models explicitly. Do not infer regulator loop
  stability, startup protection or real-device safety from a DC divider test.
- Inspect external decks, include paths and simulator control commands before
  allowing execution. Do not run untrusted `.control`, external commands or
  arbitrary models in an unrestricted shared host.

## Run and report

First obtain the `kicad` schematic analysis for the same source revision:

```sh
python3 .github/skills/spice/scripts/simulate_subcircuits.py .agent-work/circuit-check/schematic.json --output .agent-work/circuit-check/spice.json --workdir .agent-work/circuit-check/spice-work
```

Keep generated decks, logs and outputs in the declared task directory.
Record the selected simulator, exact command/exit status, model sources,
seed/corners, measured values, acceptance thresholds and skipped detections.
Do not use undeclared distributor credentials/network lookups; if the runtime
would need them, use a permitted offline/model path or stop that check.

A process that ran is not a circuit that passed. Upstream `info` results are
measurements, not verification; a generic model's `pass` does not verify the
physical part. Unknown tolerances stay unknown rather than becoming the
upstream default percentages. Report model limitations and compare expected
versus measured values before returning evidence for independent review.

No native design edits, component substitutions, shared-ledger writes or
physical operations are authorized by this skill.
See [the source lock](../kicad-happy.lock.json) and [license](../KICAD-HAPPY-LICENSE).
