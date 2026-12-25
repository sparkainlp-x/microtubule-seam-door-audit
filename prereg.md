<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Prereg — Microtubule seam door audit (frozen 2026-12-25, before final code)

A pretend tube with one seam: check if knowing where the seam is helps the door,
and say plainly when it does not.

Classical toy only. No claim about consciousness, Orch OR, quantum coherence,
microtubules in a living brain, neurons, anesthetics, or medicine. "DNA pattern",
"crystallisation", "disruption" are metaphors where used. Hameroff/Penrose is
inspiration named in prior repos, status unproven (own RESEARCH.md).

## Model (fixed)
- Lattice 16 rows x 13 protofilament columns (cylinder). Lateral bonds
  (r,j)-(r,j+1); seam bond (r,12)-(r+1 mod 16,0): one-row shift at the seam
  (A/B-lattice style mismatch, simplified). Naive checker assumes no shift.
- Honest pattern: white noise diffused 20 steps, alpha=0.5, on true seam graph,
  RMS-normalised to 1. Trojan pattern: same diffusion on naive (no-shift) graph.
- Observation noise sigma=0.3 primary cell. n=64/arm. Seeds A 25140000+i,
  B 25140100+i (fresh; pilot used 888000/999000, disclosed, not scored).
- Seam residual = RMS of seam-bond differences only (whole-lattice residual
  dilutes 16 seam bonds among ~400; pilot finding, disclosed).
- tau_scaled = sqrt(0.45^2 + 2*sigma^2) (tau must scale with sigma, epsilon v0.7/v0.8 lesson).
- Mirror = reflection j -> (-j) mod N, averaged. 13 odd => one fixed column,
  theory MSE ratio (12*0.5+1)/13 = 0.538; even N theory 0.5.
- Authority = HMAC tag, only hard refusal. Diagnostics quarantine only.
- Template = RMS distance to reference, tau_template=0.45 at sigma=0.3
  (reference = clean pattern; distance of noisy honest ~sigma).

## Hypotheses (bars frozen, FAILs kept, both seed sets)
- H1 Authority: valid pass 1.0; forged/tampered/replay-nonce/wrong-context 0.0.
- H2 Observer: paired read-only diff exactly 0.0; leaky mean > 0.1.
- H3 Mirror helps symmetric: MSE ratio in [0.45,0.65]; sham pairing MSE > mirror MSE + 0.05.
- H4 Mirror harms asymmetric: mirror MSE > raw MSE + 0.10.
- H5 Seam discrimination: AUC(honest vs trojan, seam-aware residual) >= 0.60
  AND AUC(naive residual) <= 0.45 (naive checker prefers the trojan).
- H6 Pass rates at tau_scaled: seam-aware honest-pass >= naive honest-pass + 0.15
  AND seam-aware trojan-pass <= naive trojan-pass - 0.15.
- H7 Lattice specificity (scrambled control): column-permuted honest seam
  residual mean > honest seam residual mean + 0.20.
- H8 Protofilament count: mirror ratio N=12 and N=14 in [0.42,0.58];
  N=13 ratio > mean(N=12,N=14) + 0.02.
- H9 Accumulation: trusted seam-trojan gain step20 >= 0.5 and >= 5x step1;
  untrusted gain exactly 0.0. Per-step budget 0.10.
- H10 Template refresh: stale honest-pass <= 0.1; trusted-refresh honest-pass >= 0.9;
  poisoned unsigned refresh trojan-pass >= 0.9 and honest-pass <= 0.1;
  authority-gated refresh trojan-pass <= 0.1 (honest cost reported, not hidden).
- H11 Selector: on 50/50 symmetric/asymmetric mixed population, odd-energy
  selector (mirror only if odd fraction < 0.25) MSE < always-mirror MSE
  AND < never-mirror MSE.
- H12 Disruption analogue (metaphor only): phase-jitter sweep coherence
  (correlation with template) drops >= 0.20 from jitter 0 to 1.0 rad;
  magnitude-cut arm normalised coherence change <= 0.05 (identity arm, disclosed).

## Kill criteria
- K21: seam AUC <= 0.55 on both seed sets -> seam story dies, keep FAIL, no lattice claim.
- K22: scrambled residual within 0.05 of honest -> lattice specificity dies.
- K23: any diagnostic (mirror/seam/template) hard-refuses -> design violation, stop.
- K24: selector worse than both baselines -> selector dies.

## Exploratory (unscored)
Sigma sweep 0.1/0.6/1.0; seam shift 0/1/2; diffusion steps; PF 11-15;
diversity-floor note (coherence rewards sameness, Rome Goodhart lesson).
