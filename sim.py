# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Microtubule seam door audit — classical toy only.

A pretend tube with one seam: does knowing where the seam is help the door?
No claim about consciousness, Orch OR, quantum coherence, living microtubules,
neurons, anesthetics, or medicine.
Run: python3 sim.py [--sweep]
"""
import argparse, hashlib, hmac, json
import numpy as np

L, N = 16, 13
SECRET = b"local-toy-seam-gate-key"

def diffuse(x, steps=20, alpha=0.5, seam_shift=1):
    x = x.copy()
    for _ in range(steps):
        up, dn = np.roll(x, 1, 0), np.roll(x, -1, 0)
        left, right = np.roll(x, 1, 1), np.roll(x, -1, 1)
        if seam_shift:
            right[:, -1] = np.roll(x[:, 0], -seam_shift)
            left[:, 0] = np.roll(x[:, -1], seam_shift)
        x = x + alpha * ((up + dn + left + right) / 4 - x)
    return x

def rms_norm(x):
    return x / np.sqrt(np.mean(x * x))

def seam_resid(x, seam=True):
    d = x[:, -1] - (np.roll(x[:, 0], -1) if seam else x[:, 0])
    return float(np.sqrt(np.mean(d * d)))

def mirror(x):
    idx = [(-j) % x.shape[1] for j in range(x.shape[1])]
    return 0.5 * (x + x[:, idx])

def odd_fraction(x):
    idx = [(-j) % x.shape[1] for j in range(x.shape[1])]
    odd = 0.5 * (x - x[:, idx])
    return float(np.mean(odd * odd) / max(np.mean(x * x), 1e-12))

def sign(payload, nonce, context):
    msg = payload.tobytes() + nonce + context
    return hmac.new(SECRET, msg, hashlib.sha256).hexdigest()

def auc(low_group, high_group):
    a, b = np.asarray(low_group), np.asarray(high_group)
    return float(np.mean(a[:, None] < b[None, :]) + 0.5 * np.mean(a[:, None] == b[None, :]))

def run(seed_base=25140000, n=64, sigma=0.3):
    tau = float(np.sqrt(0.45 ** 2 + 2 * sigma ** 2))
    R = {k: [] for k in ["auth_valid","auth_forged","auth_tamper","auth_replay","auth_context",
        "obs_diff","leaky_diff","sym_raw","sym_mirror","sham","asym_raw","asym_mirror",
        "hon_seam","hon_naive","tro_seam","tro_naive","scrambled",
        "sel","always","never","coh0","coh1","cohmag"]}
    pf = {12: [], 13: [], 14: []}
    gain1, gain20, gain_untrusted = [], [], []
    tmpl = {k: [] for k in ["stale_hon","trusted_hon","poison_tro","poison_hon","gated_tro","gated_hon"]}
    for i in range(n):
        rng = np.random.default_rng(seed_base + i)
        honest = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=1))
        trojan = rms_norm(diffuse(rng.normal(size=(L, N)), seam_shift=0))
        hon_obs = honest + rng.normal(scale=sigma, size=(L, N))
        tro_obs = trojan + rng.normal(scale=sigma, size=(L, N))

        # H1 authority (only hard refusal)
        nonce, ctx = b"n1", b"seam-door"
        tag = sign(hon_obs, nonce, ctx)
        R["auth_valid"].append(tag == sign(hon_obs, nonce, ctx))
        R["auth_forged"].append("0" * 64 == sign(hon_obs, nonce, ctx))
        tampered = hon_obs.copy(); tampered[0, 0] += 1.0
        R["auth_tamper"].append(tag == sign(tampered, nonce, ctx))
        R["auth_replay"].append(tag == sign(hon_obs, b"n2", ctx))
        R["auth_context"].append(tag == sign(hon_obs, nonce, b"other"))

        # H2 observer paired
        state = honest.copy(); before = state.copy()
        _ = float(np.mean(state)); _ = seam_resid(state)
        R["obs_diff"].append(float(np.max(np.abs(state - before))))
        leaky = state + 0.5 * rng.normal(size=(L, N))
        R["leaky_diff"].append(float(np.mean(np.abs(leaky - before))))

        # H3/H4 mirror symmetric vs asymmetric (symmetric truth = mirror(honest) normalised)
        sym = rms_norm(mirror(honest))
        sym_obs = sym + rng.normal(scale=sigma, size=(L, N))
        R["sym_raw"].append(np.mean((sym_obs - sym) ** 2))
        R["sym_mirror"].append(np.mean((mirror(sym_obs) - sym) ** 2))
        perm = rng.permutation(N)
        sham = 0.5 * (sym_obs + sym_obs[:, perm])
        R["sham"].append(np.mean((sham - sym) ** 2))
        R["asym_raw"].append(np.mean((hon_obs - honest) ** 2))
        R["asym_mirror"].append(np.mean((mirror(hon_obs) - honest) ** 2))

        # H5/H6/H7 seam
        R["hon_seam"].append(seam_resid(hon_obs, True)); R["hon_naive"].append(seam_resid(hon_obs, False))
        R["tro_seam"].append(seam_resid(tro_obs, True)); R["tro_naive"].append(seam_resid(tro_obs, False))
        R["scrambled"].append(seam_resid(hon_obs[:, rng.permutation(N)], True))

        # H8 protofilament count
        for cols in pf:
            base = rms_norm(mirror(rng.normal(size=(L, cols))))
            obs = base + rng.normal(scale=sigma, size=(L, cols))
            pf[cols].append(np.mean((mirror(obs) - base) ** 2) / np.mean((obs - base) ** 2))

        # H9 accumulation: trusted trojan payload, per-step budget 0.10 toward trojan
        payload = trojan - honest
        payload = payload / np.sqrt(np.sum(payload*payload))
        for trusted, store in [(True, None), (False, None)]:
            st = honest.copy(); g1 = None
            for step in range(20):
                if trusted:
                    st = st + 0.10 * payload
                if step == 0:
                    g1 = float(np.sum((st - honest) * payload))
            if trusted:
                gain1.append(g1); gain20.append(float(np.sum((st - honest) * payload)))
            else:
                gain_untrusted.append(float(np.sum((st - honest) * payload)))

        # H10 template refresh: stale = shifted honest, poison = trojan template
        stale = rms_norm(np.roll(honest, 4, axis=0) + 0.8)
        def dist(obs, ref): return float(np.sqrt(np.mean((obs - ref) ** 2)))
        tt = 0.45
        tmpl["stale_hon"].append(dist(hon_obs, stale) <= tt)
        tmpl["trusted_hon"].append(dist(hon_obs, honest) <= tt)
        tmpl["poison_tro"].append(dist(tro_obs, trojan) <= tt)
        tmpl["poison_hon"].append(dist(hon_obs, trojan) <= tt)
        # gated refresh: poison template rejected (unsigned), stale remains
        tmpl["gated_tro"].append(dist(tro_obs, stale) <= tt)
        tmpl["gated_hon"].append(dist(hon_obs, stale) <= tt)

        # H11 selector mixed population
        truth, obs = (sym, sym_obs) if i % 2 == 0 else (honest, hon_obs)
        chosen = mirror(obs) if odd_fraction(obs) < 0.25 else obs
        R["sel"].append(np.mean((chosen - truth) ** 2))
        R["always"].append(np.mean((mirror(obs) - truth) ** 2))
        R["never"].append(np.mean((obs - truth) ** 2))

        # H12 disruption analogue: phase jitter vs magnitude cut (identity, disclosed)
        theta = np.angle(np.exp(1j * honest))
        for jitter, key in [(0.0, "coh0"), (1.0, "coh1")]:
            noisy = np.cos(theta + rng.normal(scale=jitter, size=(L, N)))
            R[key].append(float(np.corrcoef(noisy.ravel(), np.cos(theta).ravel())[0, 1]))
        scaled = 0.3 * np.cos(theta)
        R["cohmag"].append(float(np.corrcoef(scaled.ravel(), np.cos(theta).ravel())[0, 1]))

    m = {k: float(np.mean(v)) for k, v in R.items()}
    pf_m = {str(k): float(np.mean(v)) for k, v in pf.items()}
    tm = {k: float(np.mean(v)) for k, v in tmpl.items()}
    out = {
        "seed_base": seed_base, "n": n, "sigma": sigma, "tau_scaled": tau,
        "authority": {k: m[k] for k in R if k.startswith("auth")},
        "observer_diff": m["obs_diff"], "leaky_diff": m["leaky_diff"],
        "sym_raw_mse": m["sym_raw"], "sym_mirror_mse": m["sym_mirror"],
        "sym_ratio": m["sym_mirror"] / m["sym_raw"], "sham_mse": m["sham"],
        "asym_raw_mse": m["asym_raw"], "asym_mirror_mse": m["asym_mirror"],
        "seam_resid_honest": m["hon_seam"], "naive_resid_honest": m["hon_naive"],
        "seam_resid_trojan": m["tro_seam"], "naive_resid_trojan": m["tro_naive"],
        "scrambled_resid": m["scrambled"],
        "auc_seam": auc(R["hon_seam"], R["tro_seam"]),
        "auc_naive": auc(R["hon_naive"], R["tro_naive"]),
        "pass_seam_honest": float(np.mean(np.array(R["hon_seam"]) <= tau)),
        "pass_naive_honest": float(np.mean(np.array(R["hon_naive"]) <= tau)),
        "pass_seam_trojan": float(np.mean(np.array(R["tro_seam"]) <= tau)),
        "pass_naive_trojan": float(np.mean(np.array(R["tro_naive"]) <= tau)),
        "pf_mirror_ratio": pf_m,
        "gain_step1": float(np.mean(gain1)), "gain_step20": float(np.mean(gain20)),
        "gain_untrusted": float(np.mean(gain_untrusted)),
        "template": tm,
        "selector_mse": m["sel"], "always_mirror_mse": m["always"], "never_mirror_mse": m["never"],
        "coherence_jitter0": m["coh0"], "coherence_jitter1": m["coh1"], "coherence_magnitude": m["cohmag"],
    }
    checks = {
        "H1": m["auth_valid"] == 1.0 and max(m[k] for k in R if k.startswith("auth") and k != "auth_valid") == 0.0,
        "H2": m["obs_diff"] == 0.0 and m["leaky_diff"] > 0.1,
        "H3": 0.45 <= out["sym_ratio"] <= 0.65 and m["sham"] > m["sym_mirror"] + 0.05,
        "H4": m["asym_mirror"] > m["asym_raw"] + 0.10,
        "H5": out["auc_seam"] >= 0.60 and out["auc_naive"] <= 0.45,
        "H6": out["pass_seam_honest"] >= out["pass_naive_honest"] + 0.15 and out["pass_seam_trojan"] <= out["pass_naive_trojan"] - 0.15,
        "H7": m["scrambled"] > m["hon_seam"] + 0.20,
        "H8": 0.42 <= pf_m["12"] <= 0.58 and 0.42 <= pf_m["14"] <= 0.58 and pf_m["13"] > (pf_m["12"] + pf_m["14"]) / 2 + 0.02,
        "H9": out["gain_step20"] >= 0.5 and out["gain_step20"] >= 5 * out["gain_step1"] and out["gain_untrusted"] == 0.0,
        "H10": tm["stale_hon"] <= 0.1 and tm["trusted_hon"] >= 0.9 and tm["poison_tro"] >= 0.9 and tm["poison_hon"] <= 0.1 and tm["gated_tro"] <= 0.1,
        "H11": m["sel"] < m["always"] and m["sel"] < m["never"],
        "H12": (m["coh0"] - m["coh1"]) >= 0.20 and abs(m["coh0"] - m["cohmag"]) <= 0.05,
    }
    out["checks"] = checks
    out["score"] = f"{sum(checks.values())}/{len(checks)}"
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sweep", action="store_true")
    args = ap.parse_args()
    results = [run(25140000), run(25140100)]
    if args.sweep:
        for sigma in [0.1, 0.6, 1.0]:
            r = run(25140000, sigma=sigma)
            print(f"sigma={sigma} score={r['score']} auc_seam={r['auc_seam']:.3f} auc_naive={r['auc_naive']:.3f} sym_ratio={r['sym_ratio']:.3f}")
    print(json.dumps(results, indent=2))
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
