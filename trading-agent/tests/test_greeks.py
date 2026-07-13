import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trading_agent.greeks import black_scholes, implied_vol  # noqa: E402


class TestBlackScholes(unittest.TestCase):
    def test_known_atm_call_value(self):
        # S=K=100, T=1, r=0, sigma=0.2 -> well-known ~7.9656 call price.
        g = black_scholes(100, 100, 1.0, 0.0, 0.20, "call")
        self.assertAlmostEqual(g.price, 7.9656, places=3)

    def test_put_call_parity(self):
        S, K, T, r, sig = 100, 110, 0.75, 0.03, 0.25
        c = black_scholes(S, K, T, r, sig, "call").price
        p = black_scholes(S, K, T, r, sig, "put").price
        # C - P = S - K e^{-rT}
        self.assertAlmostEqual(c - p, S - K * math.exp(-r * T), places=8)

    def test_delta_bounds(self):
        call = black_scholes(100, 100, 1, 0.0, 0.2, "call")
        put = black_scholes(100, 100, 1, 0.0, 0.2, "put")
        self.assertTrue(0 <= call.delta <= 1)
        self.assertTrue(-1 <= put.delta <= 0)

    def test_theta_negative_for_long_call(self):
        # Long options bleed time value: theta should be negative.
        g = black_scholes(100, 100, 0.5, 0.02, 0.3, "call")
        self.assertLess(g.theta, 0)

    def test_expiry_is_intrinsic(self):
        g = black_scholes(120, 100, 0.0, 0.05, 0.3, "call")
        self.assertEqual(g.price, 20.0)
        self.assertEqual(g.gamma, 0.0)

    def test_implied_vol_roundtrip(self):
        true_iv = 0.28
        price = black_scholes(100, 105, 0.5, 0.02, true_iv, "call").price
        recovered = implied_vol(price, 100, 105, 0.5, 0.02, "call")
        self.assertIsNotNone(recovered)
        self.assertAlmostEqual(recovered, true_iv, places=4)


if __name__ == "__main__":
    unittest.main()
