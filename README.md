<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Microtubule seam door audit

A pretend tube with one seam: we check if knowing where the seam is helps
the door, and we say plainly when it does not.

Classical toy only. No claim about consciousness, Orch OR, quantum coherence,
living microtubules, neurons, anesthetics, or medicine.

13 protofilament columns, 16 rows, seam bond shifted one row. Arms: authority
key (only hard refusal), mirror averaging, seam-aware vs naive checker,
scrambled control, protofilament count, small-step accumulation, template
refresh poison, odd-energy selector, disruption analogue (metaphor).

## Results (2026-12-25)

- **v1: 10/12 preregistered, both seed sets, H8/H11 FAILs kept.**
  Seam AUC 0.697 vs naive 0.32/0.38 (naive checker prefers the trojan).
  H8: even-N column reflection has 2 fixed columns, 13 has 1, so 13 mirror
  ratio 0.538 beats 12 (0.583) and 14 (0.571). H11 selector threshold 0.25
  too high; exploratory optimum ~0.08.
- **v2: H2-1..H2-5 + controls + integrity pass, tests 15/15.**
  Frozen v1 hashes, disjoint calib/eval/holdout splits (local unseen seeds,
  not an external runner). Holdout AUC: naive 0.278, raw 0.433, seam oracle
  0.689; paired bootstrap B3-B0 CI [0.342, 0.480]. B5 selector theta=0.08
  fitted on calib only corrects H11 without leakage. Random seam map AUC
  0.514 (gain vanishes). Guarded signed refresh: honest-pass 1.000,
  trojan-pass 0.000. Surprise kept: B4 shift2 AUC 0.759 beats oracle 0.689.
- Zero external replication. That is the bottleneck.

## Play the game

Open `game.html` in any browser — no server, no account. You are Sparky at
the seam door: pick naive / seam-aware / mirror checker, read the residual,
accept / quarantine / reject. Hard refusal needs the authority key;
diagnostics quarantine only. Noise rises each level.

## Run

`python3 sim.py --sweep` · `python3 sim_v2.py` ·
`python3 -m unittest test_sim test_sim_v2 -v`

Files: prereg.md, prereg_v2.md, schema_v2.json, sim.py, sim_v2.py,
test_sim.py, test_sim_v2.py, results.md/.json, results_v2.md/.json,
REPORT-v1.md, REPORT-v2.md, v1_frozen_sha256.txt, v1_unittest.txt,
game.html, MANIFEST.md.

From Fredericton, disability-led. Check first. Keep the break.
No one left behind.

## Licence

AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
