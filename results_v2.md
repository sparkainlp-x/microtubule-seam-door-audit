<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Microtubule seam door audit v2 — results (2026-12-25, local, nothing pushed)

Classical toy only. No consciousness / Orch OR / quantum coherence / cell
biology / medicine claim. Prereg `prereg_v2.md` + `schema_v2.json` frozen
before v2 code. V1 frozen (`v1_frozen_sha256.txt`, `v1_unittest.txt` 8/8,
H8/H11 FAILs intact). Splits disjoint n=128 pairs each: calib 25210000,
eval 25210200, holdout 25210400 (local unseen seeds, NOT external runner;
zero external replication). Tests v2 7/7. Metrics decoupled: integrity
invariants exact, triage AUC/PR-AUC/MSE with paired bootstrap 10,000.

## Measured (sigma=0.3 primary)
- AUC holdout: B0 naive 0.278, B1 raw 0.433, B3 seam oracle 0.689,
  B4 shift0 0.278 (=B0, as constructed), B4 shift2 0.759, B4 multi 0.617,
  random seam map 0.514. Calib/eval replicate (B3 0.728/0.680, B0 0.347/0.337).
- Paired bootstrap holdout: B3−B0 AUC diff 95% CI [0.342, 0.480];
  B3−B1 [0.179, 0.333]; B0 AUC CI [0.221, 0.337] (inversion significant);
  B3 AUC CI [0.624, 0.751].
- Trojan pass at calib-fitted tau (90th pct calib honest): holdout B3 0.625
  vs B0 0.984, B1 0.961. Honest pass ~0.90 by construction of tau.
- B5 selector theta=0.08 fitted on calib ONLY: MSE eval 0.0685 / holdout
  0.0688 vs never-mirror 0.0895/0.0905, always-mirror 0.1486/0.1438;
  equals best fixed threshold out-of-sample in both splits. H11 corrected
  without leakage.
- H2-3 axes: N=11–15 column/bond ratios all within 0.01 of fixed-point
  theory (fixed+(N−fixed)/2)/N. Even N: column 0.592/0.575 (2 fixed) vs
  bond 0.502/0.505 (0 fixed); odd N ~0.53–0.54 both axes (1 fixed).
  Axis placement, not absolute N, is the variable. No N optimum claimed.
- Controls: random seam map AUC 0.514 (gain vanishes, geometry real in-toy);
  out-of-family trojan (sinusoid generator) B3 AUC 0.951 — seam score does
  not mislead OOF here; sinusoids are simply far from seam-diffused honest.
- Sigma grid eval B3 AUC: 0.742 / 0.680 / 0.583 / 0.549 at 0.1/0.3/0.6/1.0;
  B0 inversion fades 0.277 → 0.479. Scope named.
- Refresh stream (30 steps, gradual honest drift, poison every 5):
  unbounded honest-pass 0.833, trojan-pass 0.167; static 0.253 / 0.000;
  guarded (signed + hysteresis drift window [0.05,0.60]) 1.000 / 0.000.
  Guarded Pareto-dominates both in-toy. Latency metric as coded saturated
  at step 1 for all arms — disclosed, not scored; honest-pass rate is the
  informative axis here.
- Integrity exact all splits: forged/tamper/replay/context pass 0,
  observer diff 0.0. Diagnostics quarantine only, never hard-refuse.

## Checks / kills
H2-1, H2-2, H2-3, H2-4, H2-5, both controls, integrity: all pass.
K25/K26/K27/K29 not triggered.

## Honest surprises / limits
- **B4 shift2 AUC 0.759 > B3 oracle 0.689** (eval 0.733 > 0.680): a wrong
  seam map discriminates better than the true one in this construction,
  because mismatch distance grows differently for seam-diffused honest vs
  naive-diffused trojan. Unscored, disclosed: "oracle" is an upper bound
  only for honest-pass calibration, not for AUC. Do not tune shift on
  holdout — that would be leakage; a shift-sweep prereg would be v3.
- Trojan pass 0.625 at 90%-honest tau: seam score alone is a weak door;
  authority key remains the only hard refusal.
- By construction: diffusion graphs, seam shift 1, HMAC key + seam map
  custody assumed, refresh drift/poison schedule, sinusoid OOF family.
- Holdout is local unseen seeds. External withheld-seed replication is
  still the bottleneck; bundle = this directory + prereg_v2 + schema.

Run: `python3 sim_v2.py` · Tests: `python3 -m unittest test_sim_v2 -v`
