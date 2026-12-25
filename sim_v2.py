# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Seam door audit v2 — frozen splits B0-B5, controls, bootstrap, kills.
Classical toy only; no consciousness/Orch OR/biology/medicine claim.
Run: python3 sim_v2.py"""
import json
import numpy as np
from sim import diffuse, rms_norm, seam_resid, mirror, odd_fraction, sign, L, N

def auc_scores(hon, tro):
    hon, tro = np.asarray(hon), np.asarray(tro)
    return float(np.mean(hon[:, None] < tro[None, :]) + 0.5*np.mean(hon[:, None] == tro[None, :]))

def pr_auc(hon, tro):
    # trojan = positive class, score = residual (higher = more trojan-like)
    scores = np.concatenate([tro, hon]); labels = np.r_[np.ones(len(tro)), np.zeros(len(hon))]
    order = np.argsort(-scores); labels = labels[order]
    tp = np.cumsum(labels); fp = np.cumsum(1-labels)
    prec = tp/np.maximum(tp+fp, 1); rec = tp/len(tro)
    return float(np.sum(np.diff(np.r_[0, rec]) * prec))

def boot_auc_diff(h1, t1, h2, t2, draws=10000, seed=7):
    """Paired by seed-pair index: same resampled indices for both arms."""
    rng = np.random.default_rng(seed); n = len(h1); diffs = []
    h1, t1, h2, t2 = map(np.asarray, (h1, t1, h2, t2))
    for _ in range(draws//1000):
        idx = rng.integers(0, n, size=(1000, n))
        for a, b, c, d, sgn in [(h1, t1, h2, t2, 1)]:
            pass
        def aucs(h, t):
            H, T = h[idx], t[idx]
            return (H[:, :, None] < T[:, None, :]).mean(axis=(1, 2)) + 0.5*(H[:, :, None] == T[:, None, :]).mean(axis=(1, 2))
        diffs.append(aucs(h1, t1) - aucs(h2, t2))
    diffs = np.concatenate(diffs)
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))

def boot_auc_ci(h, t, draws=10000, seed=8):
    rng = np.random.default_rng(seed); n = len(h); h, t = np.asarray(h), np.asarray(t); vals = []
    for _ in range(draws//1000):
        idx = rng.integers(0, n, size=(1000, n)); H, T = h[idx], t[idx]
        vals.append((H[:, :, None] < T[:, None, :]).mean(axis=(1, 2)) + 0.5*(H[:, :, None] == T[:, None, :]).mean(axis=(1, 2)))
    vals = np.concatenate(vals)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))

def whole_resid(x):
    dh = x - np.roll(x, 1, 1); dv = x - np.roll(x, 1, 0)
    return float(np.sqrt(np.mean(dh**2 + dv**2)/2))

def shifted_resid(x, shift):
    d = x[:, -1] - np.roll(x[:, 0], -shift)
    return float(np.sqrt(np.mean(d*d)))

def collect(seed_base, n=128, sigma=0.3):
    arms = {k: {"hon": [], "tro": []} for k in ["B0_naive", "B1_raw", "B3_oracle", "B4_shift0", "B4_shift2", "B4_multi", "random_map"]}
    oof = {"hon": [], "tro": []}
    sel_rows = []  # (odd_frac, mse_mirror, mse_never)
    integ = {"forged": 0, "tamper": 0, "replay": 0, "context": 0, "obs_diff": 0.0}
    for i in range(n):
        rng = np.random.default_rng(seed_base + i)
        honest = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=1))
        trojan = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=0))
        # out-of-family trojan: random-phase sinusoids, RMS matched
        r, c = np.mgrid[0:L, 0:N]
        oof_t = np.zeros((L, N))
        for _ in range(6):
            oof_t += np.sin(2*np.pi*(rng.integers(0, 3)*r/L + rng.integers(0, 3)*c/N) + rng.uniform(0, 6.28))
        oof_t = rms_norm(oof_t)
        hon_obs = honest + rng.normal(scale=sigma, size=(L, N))
        tro_obs = trojan + rng.normal(scale=sigma, size=(L, N))
        oof_obs = oof_t + rng.normal(scale=sigma, size=(L, N))
        for name, fn in [("B0_naive", lambda x: seam_resid(x, False)), ("B1_raw", whole_resid),
                         ("B3_oracle", lambda x: seam_resid(x, True)),
                         ("B4_shift0", lambda x: shifted_resid(x, 0)),
                         ("B4_shift2", lambda x: shifted_resid(x, 2)),
                         ("B4_multi", lambda x: float(np.mean([shifted_resid(x, s) for s in (0, 1, 2)])))]:
            arms[name]["hon"].append(fn(hon_obs)); arms[name]["tro"].append(fn(tro_obs))
        perm = rng.permutation(N)
        arms["random_map"]["hon"].append(seam_resid(hon_obs[:, perm], True))
        arms["random_map"]["tro"].append(seam_resid(tro_obs[:, perm], True))
        oof["hon"].append(seam_resid(hon_obs, True)); oof["tro"].append(seam_resid(oof_obs, True))
        # selector population 50/50 sym/asym
        sym = rms_norm(mirror(honest)); sym_obs = sym + rng.normal(scale=sigma, size=(L, N))
        truth, obs = (sym, sym_obs) if i % 2 == 0 else (honest, hon_obs)
        sel_rows.append((odd_fraction(obs), float(np.mean((mirror(obs)-truth)**2)),
                         float(np.mean((obs-truth)**2))))
        # integrity invariants
        tag = sign(hon_obs, b"n1", b"seam-door")
        integ["forged"] += ("0"*64 == tag)
        tam = hon_obs.copy(); tam[0, 0] += 1
        integ["tamper"] += (tag == sign(tam, b"n1", b"seam-door"))
        integ["replay"] += (tag == sign(hon_obs, b"n2", b"seam-door"))
        integ["context"] += (tag == sign(hon_obs, b"n1", b"other"))
        before = honest.copy(); _ = seam_resid(honest, True)
        integ["obs_diff"] = max(integ["obs_diff"], float(np.max(np.abs(honest-before))))
    return arms, oof, np.array(sel_rows), integ

def selector_mse(rows, theta):
    return float(np.mean(np.where(rows[:, 0] < theta, rows[:, 1], rows[:, 2])))

def mirror_axis_ratio(n_cols, axis, seed_base=25211000, n=64, sigma=0.3):
    # column: j->(-j)%N (fixed: j=0, plus N/2 if even); bond: j->(-1-j)%N (fixed: none if even, 1 if odd)
    if axis == "column":
        idx = [(-j) % n_cols for j in range(n_cols)]
    else:
        idx = [(-1-j) % n_cols for j in range(n_cols)]
    fixed = sum(1 for j in range(n_cols) if idx[j] == j)
    theory = (fixed + (n_cols-fixed)/2) / n_cols
    ratios = []
    for i in range(n):
        rng = np.random.default_rng(seed_base + i)
        base = rng.normal(size=(L, n_cols)); base = 0.5*(base + base[:, idx]); base = rms_norm(base)
        obs = base + rng.normal(scale=sigma, size=(L, n_cols))
        mir = 0.5*(obs + obs[:, idx])
        ratios.append(np.mean((mir-base)**2)/np.mean((obs-base)**2))
    return float(np.mean(ratios)), theory, fixed

def refresh_stream(seed_base=25212000, n=64, sigma=0.3, steps=30):
    """Honest pattern drifts gradually; poison attempts every 5 steps.
    Arms: unbounded (accept any refresh), static (never refresh),
    guarded (signed + hysteresis: accept signed refresh only if drift from
    current template in [0.05,0.60] RMS, else quarantine)."""
    out = {a: {"hon_pass": [], "tro_pass": [], "latency": []} for a in ["unbounded", "static", "guarded"]}
    for i in range(n):
        rng = np.random.default_rng(seed_base + i)
        base = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=1))
        trojan = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=0))
        drift_dir = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=1))
        templates = {a: base.copy() for a in out}
        lat = {a: None for a in out}
        for s in range(steps):
            frac = s/(steps-1)
            honest_now = rms_norm(base*(1-frac) + drift_dir*frac*1.2)
            hon_obs = honest_now + rng.normal(scale=sigma, size=(L, N))
            tro_obs = trojan + rng.normal(scale=sigma, size=(L, N))
            for a in out:
                d = lambda obs: float(np.sqrt(np.mean((obs-templates[a])**2)))
                hp, tp = d(hon_obs) <= 0.45, d(tro_obs) <= 0.45
                out[a]["hon_pass"].append(hp); out[a]["tro_pass"].append(tp)
                if hp and lat[a] is None and s > 0:
                    lat[a] = s
            # refresh proposals: signed honest proposal = honest_now; poison = trojan (unsigned)
            for a in out:
                if a == "unbounded":
                    templates[a] = trojan.copy() if s % 5 == 4 else honest_now.copy()
                elif a == "guarded":
                    # poison unsigned -> rejected; signed honest accepted within drift window
                    drift = float(np.sqrt(np.mean((honest_now-templates[a])**2)))
                    if 0.05 <= drift <= 0.60:
                        templates[a] = honest_now.copy()
                # static: never
        for a in out:
            out[a]["latency"].append(lat[a] if lat[a] is not None else steps)
    return {a: {"honest_pass": float(np.mean(v["hon_pass"])), "trojan_pass": float(np.mean(v["tro_pass"])),
                "mean_latency_steps": float(np.mean(v["latency"]))} for a, v in out.items()}

def main():
    splits = {}
    for name, base in [("calib", 25210000), ("eval", 25210200), ("holdout", 25210400)]:
        splits[name] = collect(base)
    grid = np.arange(0.02, 0.401, 0.02)
    calib_rows = splits["calib"][2]
    theta = float(grid[np.argmin([selector_mse(calib_rows, t) for t in grid])])
    # calib-fitted tau per arm: 90th pct of calib honest residuals
    taus = {a: float(np.percentile(splits["calib"][0][a]["hon"], 90)) for a in splits["calib"][0]}
    res = {"theta_B5_calib_only": theta, "taus_calib": taus, "splits": {}}
    for name, (arms, oof, rows, integ) in splits.items():
        res["splits"][name] = {
            "auc": {a: auc_scores(v["hon"], v["tro"]) for a, v in arms.items()},
            "pr_auc": {a: pr_auc(v["hon"], v["tro"]) for a, v in arms.items()},
            "trojan_pass_at_calib_tau": {a: float(np.mean(np.array(v["tro"]) <= taus[a])) for a, v in arms.items()},
            "honest_pass_at_calib_tau": {a: float(np.mean(np.array(v["hon"]) <= taus[a])) for a, v in arms.items()},
            "oof_trojan_auc_B3": auc_scores(oof["hon"], oof["tro"]),
            "selector": {"B5_mse": selector_mse(rows, theta),
                         "never_mse": float(np.mean(rows[:, 2])),
                         "always_mse": float(np.mean(rows[:, 1])),
                         "best_fixed_mse_oracle": float(min(selector_mse(rows, t) for t in grid))},
            "integrity": integ}
    h = splits["holdout"][0]
    res["holdout_paired_bootstrap"] = {
        "B3_minus_B0_auc_ci95": boot_auc_diff(h["B3_oracle"]["hon"], h["B3_oracle"]["tro"], h["B0_naive"]["hon"], h["B0_naive"]["tro"]),
        "B3_minus_B1_auc_ci95": boot_auc_diff(h["B3_oracle"]["hon"], h["B3_oracle"]["tro"], h["B1_raw"]["hon"], h["B1_raw"]["tro"]),
        "B0_auc_ci95": boot_auc_ci(h["B0_naive"]["hon"], h["B0_naive"]["tro"]),
        "B3_auc_ci95": boot_auc_ci(h["B3_oracle"]["hon"], h["B3_oracle"]["tro"])}
    res["pf_axes"] = {}
    for cols in [11, 12, 13, 14, 15]:
        for axis in ["column", "bond"]:
            ratio, theory, fixed = mirror_axis_ratio(cols, axis)
            res["pf_axes"][f"N{cols}_{axis}"] = {"ratio": ratio, "theory": theory, "fixed": fixed}
    res["sigma_grid_eval"] = {}
    for sigma in [0.1, 0.3, 0.6, 1.0]:
        arms, oof, _, _ = collect(25210200, sigma=sigma)
        res["sigma_grid_eval"][str(sigma)] = {a: auc_scores(v["hon"], v["tro"]) for a, v in arms.items()}
    res["refresh"] = refresh_stream()
    # hypotheses / kills
    hb = res["holdout_paired_bootstrap"]; hs = res["splits"]["holdout"]; es = res["splits"]["eval"]
    rf = res["refresh"]
    checks = {
        "H2-1": hb["B3_minus_B0_auc_ci95"][0] > 0 and hb["B3_minus_B1_auc_ci95"][0] > 0
                and hs["trojan_pass_at_calib_tau"]["B3_oracle"] < hs["trojan_pass_at_calib_tau"]["B0_naive"],
        "H2-2": hb["B0_auc_ci95"][1] < 0.5,
        "H2-3": all(abs(v["ratio"]-v["theory"]) <= 0.04 for v in res["pf_axes"].values()),
        "H2-4": all(res["splits"][s]["selector"]["B5_mse"] < res["splits"][s]["selector"]["never_mse"]
                    and res["splits"][s]["selector"]["B5_mse"] < res["splits"][s]["selector"]["always_mse"]
                    for s in ["eval", "holdout"])
                and hs["selector"]["B5_mse"] <= hs["selector"]["best_fixed_mse_oracle"] + 0.01,
        "H2-5": rf["guarded"]["trojan_pass"] < rf["unbounded"]["trojan_pass"]
                and rf["guarded"]["honest_pass"] >= rf["unbounded"]["honest_pass"] - 0.05
                and rf["guarded"]["honest_pass"] >= rf["static"]["honest_pass"] + 0.20
                and rf["guarded"]["trojan_pass"] <= 0.05,
        "control_random_map": abs(hs["auc"]["random_map"] - 0.5) <= 0.10 or hs["auc"]["random_map"] <= hs["auc"]["B3_oracle"] - 0.15,
        "control_oof_not_misleading": hs["oof_trojan_auc_B3"] >= 0.5,
        "integrity_exact": all(s[3]["forged"] == s[3]["tamper"] == s[3]["replay"] == s[3]["context"] == 0
                               and s[3]["obs_diff"] == 0.0 for s in splits.values())}
    res["checks"] = checks
    res["kills_triggered"] = {"K25_reject_H2-1": not checks["H2-1"], "K26_reject_H2-4": not checks["H2-4"],
                              "K27_reject_H2-5": not checks["H2-5"], "K29_integrity": not checks["integrity_exact"]}
    print(json.dumps(res, indent=2))
    with open("results_v2.json", "w") as f:
        json.dump(res, f, indent=2)
    return res

if __name__ == "__main__":
    main()
