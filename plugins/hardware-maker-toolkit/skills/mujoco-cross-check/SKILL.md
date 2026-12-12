---
name: mujoco-cross-check
description: Compare an existing rigid-body simulation with reproducible MuJoCo fixtures and explicit numerical tolerances. Use for MuJoCo照合、剛体シミュレーション検証、慣性と軌道の比較.
compatibility: MuJoCo 3.x Python API; record the exact installed version, model compiler and integrator. Confirm the existing simulator's engine before claiming independence.
metadata:
  discipline: simulation
  phase: verification
  kind: tool
---

# MuJoCo cross-check

Do not replace the existing simulator. A second setup using the same engine is
a model/configuration cross-check, not independent-engine validation.

1. Freeze both models and inputs: units, frame convention, mass/inertia,
   initial pose/velocity, forces, contacts, actuator limits and timestep.
2. Separate synthetic fixtures from physical-design proxies. Unknown actual
   motor, friction or mass inputs remain unknown rather than fitted to success.
3. Choose an analytical fixture first: free fall with no contacts, torque-free
   rotation or an internal-torque angular-momentum test.
4. State observables and absolute/relative tolerances before running.
   Record integrator and solver settings; evaluate timestep convergence.
5. Run both paths on identical inputs. Compare sampled states, energy/momentum
   invariants and event times; account for quaternion sign equivalence.
6. Inspect contact/actuator semantics and avoid double-counting articulated mass.
   A visually similar video cannot replace numerical trajectory comparisons.

Return input/output hashes, versions, thresholded differences, invariants,
convergence results and model limitations. Results do not authorize real-world
balance control, physical testing or structural safety.

Reference: [MuJoCo documentation](https://mujoco.readthedocs.io/en/stable/).
