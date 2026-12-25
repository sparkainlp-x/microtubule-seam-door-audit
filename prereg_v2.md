<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg v2 — Microtubule seam door audit (frozen 2026-12-25, before v2 code)

Classical toy only. No inference about consciousness, Orch OR, quantum
coherence, cell biology, or medicine. V1 frozen: SHA256 in
`v1_frozen_sha256.txt`, unittest output `v1_unittest.txt` (8/8), H8/H11
FAILs intact, never edited retroactively.

## Splits (strict, disjoint, anti-leakage)
- calib: seeds 25210000+i, n=128 pairs. ONLY split allowed to fit
  thresholds (B5 selector, pass tau per arm).
- eval: seeds 25210200+i, n=128 pairs. Model selection / H2-4 check.
- holdout: seeds 25210400+i, n=128 pairs, never used in development.
  NOTE: local unseen seeds, NOT an external runner — zero external
  replication still stated. External withheld-seed run remains required
  before any robustness claim.
- Primary cell sigma=0.3. Sigma grid {0.1,0.3,0.6,1.0} on eval (scope).
- Metrics decoupled: (1) integrity invariants exact (authority forged/
  tamper/replay/context pass = 0.0, observer diff = 0.0); (2) triage
  quality AUC / PR-AUC / MSE with paired-by-seed bootstrap 10,000 draws,
  95% CI. No single aggregated score.

## Arms
- B0 naive: seam residual assuming no shift.
- B1 raw: whole-lattice neighbour residual, no seam focus, no mirror.
- B2 bounds: always-mirror / never-mirror MSE on mixed sym/asym population.
- B3 seam oracle: true seam map residual (upper bound; label-leak detector).
- B4 stale/shifted seam map: assumed shift in {0,2} and multi-seam map
  (true shift 1), plus random permuted seam map control.
- B5 selector: mirror only if odd-fraction < theta, theta fitted on calib
  ONLY from grid 0.02..0.40 step 0.02 minimising calib MSE.

## Hypotheses (bars frozen, FAILs kept)
- H2-1: holdout paired AUC B3 > B0 AND B3 > B1, lower 95% CI of paired
  difference > 0 for both; trojan pass at calib-fitted tau lower for B3
  than B0.
- H2-2: holdout B0 AUC < 0.5 with upper 95% CI < 0.5 (naive inversion).
- H2-3: N in {11,12,13,14,15}, column vs bond axis: measured mirror MSE
  ratio within 0.04 of group-action theory (fixed_points + (N-fixed)/2)/N
  for every N/axis; no absolute-N optimum claimed.
- H2-4: B5 (calib-fitted) MSE on eval AND holdout < best fixed-threshold
  selector from same grid evaluated out-of-sample is NOT required (that
  would be oracle); instead B5 < never-mirror AND B5 < always-mirror on
  both, and B5 within 0.01 MSE of best fixed threshold on holdout.
- H2-5: refresh stream (gradual honest shift + poison attempts):
  signed+hysteresis+drift-guard arm Pareto-dominates unbounded refresh
  (trojan-pass lower, honest-pass no lower by >0.05) AND beats static
  HMAC+fixed quarantine on honest-pass by >=0.20 at trojan-pass <=0.05.

## Controls / stress
- Random seam map (permuted columns): AUC within 0.10 of 0.5 or below B3-0.15.
- Out-of-family trojan: generator distinct from diffusion (random-phase
  sinusoid lattice, RMS-matched): B3 AUC reported; no bar (scope probe),
  kill if B3 AUC < 0.5 (worse than chance = seam score misleads OOF).
- Sigma grid, seam shifts {0,1,2,multi} on eval.

## Kill criteria
- K25 reject H2-1 if paired CI lower bound <= 0 on holdout (either vs B0/B1).
- K26 reject H2-4 if B5 fails to beat never-mirror on eval or holdout.
- K27 reject H2-5 if no Pareto point beats static+quarantine per H2-5 bar.
- K28 any diagnostic hard-refuses -> design violation, stop.
- K29 integrity invariant nonzero -> stop, bug not result.
