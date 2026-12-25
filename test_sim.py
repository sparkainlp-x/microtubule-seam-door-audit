# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from sim import diffuse, rms_norm, seam_resid, mirror, odd_fraction, sign, auc, run, L, N

class TestSeam(unittest.TestCase):
    def test_mirror_symmetric_idempotent(self):
        x = np.random.default_rng(1).normal(size=(L, N))
        self.assertTrue(np.allclose(mirror(mirror(x)), mirror(x)))
    def test_mirror_fixed_column_13(self):
        x = np.random.default_rng(2).normal(size=(L, N))
        self.assertTrue(np.allclose(mirror(x)[:, 0], x[:, 0]))
    def test_odd_fraction_symmetric_zero(self):
        x = mirror(np.random.default_rng(3).normal(size=(L, N)))
        self.assertAlmostEqual(odd_fraction(x), 0.0, places=12)
    def test_seam_resid_shifted_pattern(self):
        # pattern constant along seam bond: x[r,12]=x[r+1,0]
        x = np.zeros((L, N)); x[:, 0] = np.arange(L); x[:, 12] = np.roll(np.arange(L), -1)
        self.assertAlmostEqual(seam_resid(x, True), 0.0)
        self.assertGreater(seam_resid(x, False), 0.5)
    def test_authority(self):
        x = np.ones((L, N))
        self.assertEqual(sign(x, b"n", b"c"), sign(x, b"n", b"c"))
        self.assertNotEqual(sign(x, b"n", b"c"), sign(x, b"m", b"c"))
    def test_auc(self):
        self.assertEqual(auc([0.1, 0.2], [0.3, 0.4]), 1.0)
        self.assertEqual(auc([0.3, 0.4], [0.1, 0.2]), 0.0)
    def test_diffuse_normalised(self):
        x = rms_norm(diffuse(np.random.default_rng(4).normal(size=(L, N))))
        self.assertAlmostEqual(float(np.sqrt(np.mean(x * x))), 1.0, places=9)
    def test_run_score_shape(self):
        r = run(25140000, n=8)
        self.assertEqual(len(r["checks"]), 12)
        self.assertEqual(r["observer_diff"], 0.0)
        self.assertEqual(r["gain_untrusted"], 0.0)

if __name__ == "__main__":
    unittest.main()
