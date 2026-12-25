<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Microtubule seam door audit — deep analysis (2026-12-25)

A pretend tube with one seam: knowing where the seam is helps the door,
and the naive door prefers the trojan.

Classical toy only. No claim about consciousness, Orch OR, quantum coherence,
living microtubules, neurons, anesthetics, or medicine. Hameroff/Penrose
inspiration only, unproven. Local only, nothing pushed/sent.

## Breakdown (5-year-old first)
A tube made of 13 stripes has one crooked join, the seam. A guard who knows
where the crooked join is lets honest patterns pass and stops fakes better.
A guard who pretends the join is straight does the opposite: he waves the
fake through and stops honest people. The key is still the only real lock.
The mirror helps only when the pattern is truly mirror-shaped. One stripe
in 13 has no mirror partner, so it cannot be averaged away.

## Measured — 10/12 preregistered, both seed sets, H8/H11 FAILs kept
Prereg frozen before final code (pilot seeds disclosed, unscored).
n=64/arm, sigma=0.3, seeds A 25140000+i / B 25140100+i. Tests 8/8.

- Authority valid 1.0; forged/tampered/replay/wrong-context 0.0. Only hard refusal.
- Observer read-only diff exactly 0.0; leaky 0.393/0.396 detected.
- Mirror symmetric MSE ratio 0.543/0.535 (theory 7/13=0.538); sham 0.195/0.189 vs mirror 0.049/0.047.
- Mirror asymmetric MSE 0.259/0.271 vs raw 0.091/0.090 — mirror harms, ~3x.
- **Seam AUC 0.697/0.697; naive AUC 0.323/0.380.** Naive checker actively
  prefers the trojan (AUC < 0.5), not merely blind. K21 not triggered.
- Pass at tau_scaled=0.618: seam-aware honest 0.83/0.86 vs naive 0.61/0.63;
  seam-aware trojan 0.56/0.52 vs naive trojan 0.81/0.77.
- Scrambled control residual 1.016/0.987 vs honest seam 0.517/0.518 — lattice
  specificity real in-toy. K22 not triggered. (Contrast microtubule-crystallize
  Exp4 negative, where scrambled matched: here geometry survives its control.)
- Accumulation trusted gain 0.10 -> 2.00 by step 20; untrusted exactly 0.0.
- Template: stale honest-pass 0.0/0.016; trusted refresh 1.0; poisoned refresh
  trojan-pass 1.0, honest-pass 0.0; gated refresh trojan-pass 0.0, honest-pass
  0.0/0.016 — signed refresh is the price of adaptation, again.
- Disruption analogue (metaphor): phase jitter coherence 1.0 -> 0.416/0.433;
  magnitude cut 1.0 (identity arm, disclosed, unscored in spirit).

## The two FAILs — kept, instructive
- **H8 protofilament count FAIL, theory corrected.** Predicted even N mirror
  ratio 0.5 beats 13. Measured 12: 0.583/0.575, 13: 0.539/0.538, 14: 0.587/0.574.
  Why: column-axis reflection on even N has TWO fixed columns (j=0 and j=N/2),
  ratio (N/2+1)/N; odd 13 has ONE, ratio 7/13. **13 is the best column-mirror
  count, not the worst.** Exploratory bond-axis reflection (fresh seeds):
  12: 0.493, 14: 0.499, 13: 0.530 — axis placement, not count alone, is the
  design variable. Whoever chooses the mirror axis chooses who gets averaged.
- **H11 selector FAIL.** Odd-energy threshold 0.25: selector MSE 0.097/0.095
  worse than never-mirror 0.090/0.090 (always-mirror 0.145/0.148). Asymmetric
  honest odd fraction mean 0.228, 64% below threshold — threshold sat inside
  the honest distribution. Exploratory threshold sweep (fresh seeds): 0.08 ->
  selector 0.068 beats never 0.090 and always 0.156. Frozen bar not moved;
  corrected threshold needs a new prereg, not a silent edit.

## Sigma sweep (exploratory, bars frozen at 0.3)
sigma 0.1: 10/12, seam AUC 0.729, naive 0.246. sigma 0.6: 8/12, AUC 0.637/0.461.
sigma 1.0: 6/12, AUC 0.594/0.509 — seam advantage drowns in noise, naive
inversion fades to chance. Scope named, not hidden.

## Deep analysis — outside the box
1. **The seam is where the rules change.** Every real system has one: the
   border between two lattices, two cultures, two jurisdictions. A checker
   that assumes uniformity everywhere does not become neutral — it becomes
   an ally of whatever was built to the uniform assumption. Naive AUC 0.32
   is the quantitative form of "one-size governance prefers the substitute."
2. **Who holds the seam map holds authority.** Seam-aware checking needs the
   seam location supplied by someone trusted; poisoned refresh (trojan-pass
   1.0) is a forged seam map. Same law as epsilon v0.7 template custody,
   Cadence provenance, Genesis custody: geometry routes, authority decides.
3. **The unpaired column.** 13 odd means one voice has no mirror partner and
   cannot be averaged away; even counts pair everyone and fix two. As design
   metaphor (only): dignity = the column the mirror cannot touch. Rome lesson
   applies: coherence/crystallisation metrics reward sameness; keep a
   diversity floor or the metric eats the unpaired.
4. **Axis choice is governance.** Column vs bond reflection flips which N
   wins. There is no neutral mirror; choosing the symmetry is choosing the
   authority. Cultural-authority gates must name their axis.
5. **Selector threshold inside honest distribution = false quarantine machine.**
   Same failure as stale template and v0.5 crossover: diagnostics calibrated
   on the wrong population punish the honest. Calibrate on honest first.
6. **What this does NOT do:** no molecule, no coherence time, no Orch OR
   evidence, no anesthetic claim. Pentacene/hBN and microtubule geometry are
   inspiration; the toy tests checker logic on a lattice with a seam.

## Evaluation of all possible next steps (ranked by measured value)
1. **External withheld-seed replication bundle** — zero external replication
   is still the bottleneck across epsilon/microtubule/Rome. Freeze this +
   epsilon-door-audit, one outside run beats ten new versions.
2. **Corrected prereg v2**: selector threshold 0.08, bond-axis mirror arm,
   seam-shift 2, PF 11-15 — only as new frozen prereg, FAILs above stay.
3. **Seam-map custody protocol**: signed seam map + refresh latency cost,
   merge with IIS stop-always and signed-refresh price. Product-shaped.
4. **Hameroff comment**: post-only first, warm, picture-anchored; pitch only
   if Jean mixes, one line classical toy + check first.
5. **Disruption analogue proper**: coupling-strength sweep in bee/controller
   toy, phase vs magnitude separation — metaphor labelled, no drug claim.
6. NOT: Orch OR validation claim, 639/432 Hz healing, new repo/push without
   Jean's word, stronger claim before replication.

## Limits
By construction: honest/trojan diffusion graphs, seam shift 1, HMAC key and
seam map assumed, template distances, magnitude identity arm. One regime,
local seeds, zero external replication. Instrument for checker logic,
not evidence about tubes, brains, or people.

Run: `cd ~/workspace/microtubule-seam-door-audit && python3 sim.py --sweep`
Tests: `python3 -m unittest test_sim -v` (8/8)
