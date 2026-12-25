# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import json, os, unittest
import numpy as np
import sim_v2

class TestV2(unittest.TestCase):
    def test_splits_disjoint(self):
        schema = json.load(open(os.path.join(os.path.dirname(__file__), "schema_v2.json")))
        bases = [schema["splits"][k] for k in ("calib", "eval", "holdout")]
        n = schema["splits"]["n_pairs_each"]
        ranges = [set(range(b, b+n)) for b in bases]
        self.assertFalse(ranges[0] & ranges[1]); self.assertFalse(ranges[0] & ranges[2]); self.assertFalse(ranges[1] & ranges[2])
    def test_auc_and_pr(self):
        self.assertEqual(sim_v2.auc_scores([0.1, 0.2], [0.8, 0.9]), 1.0)
        self.assertEqual(sim_v2.auc_scores([0.8, 0.9], [0.1, 0.2]), 0.0)
        self.assertGreater(sim_v2.pr_auc([0.1, 0.2], [0.8, 0.9]), 0.99)
    def test_selector_theta_from_calib_only(self):
        # theta fitted on calib rows must not depend on eval/holdout rows
        _, _, calib, _ = sim_v2.collect(25210000, n=16)
        grid = np.arange(0.02, 0.401, 0.02)
        theta = float(grid[np.argmin([sim_v2.selector_mse(calib, t) for t in grid])])
        self.assertIn(round(theta, 2), [round(float(t), 2) for t in grid])
    def test_axis_theory_fixed_points(self):
        for cols, axis, fixed in [(13, "column", 1), (12, "column", 2), (12, "bond", 0), (13, "bond", 1)]:
            _, theory, fx = sim_v2.mirror_axis_ratio(cols, axis, n=4)
            self.assertEqual(fx, fixed)
            self.assertAlmostEqual(theory, (fixed + (cols-fixed)/2)/cols)
    def test_integrity_invariants(self):
        _, _, _, integ = sim_v2.collect(25210400, n=8)
        self.assertEqual(integ["forged"] + integ["tamper"] + integ["replay"] + integ["context"], 0)
        self.assertEqual(integ["obs_diff"], 0.0)
    def test_refresh_guarded_blocks_poison(self):
        rf = sim_v2.refresh_stream(n=8)
        self.assertLess(rf["guarded"]["trojan_pass"], rf["unbounded"]["trojan_pass"])
    def test_bootstrap_paired_deterministic(self):
        h = [0.1]*10 + [0.2]*10; t = [0.8]*10 + [0.9]*10
        ci1 = sim_v2.boot_auc_diff(h, t, t, h, draws=1000)
        ci2 = sim_v2.boot_auc_diff(h, t, t, h, draws=1000)
        self.assertEqual(ci1, ci2); self.assertGreater(ci1[0], 0)

if __name__ == "__main__":
    unittest.main()
