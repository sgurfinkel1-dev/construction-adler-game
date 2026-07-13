import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trading_agent.backtest import (  # noqa: E402
    buy_and_hold,
    max_drawdown,
    run_backtest,
    sharpe_ratio,
)


class TestBacktest(unittest.TestCase):
    def test_buy_and_hold_matches_price_return(self):
        prices = [100, 110, 121]  # +10% then +10%
        res = run_backtest(prices, buy_and_hold)
        self.assertAlmostEqual(res.total_return, 0.21, places=6)

    def test_no_lookahead_flat_strategy_is_flat(self):
        prices = [100, 90, 120, 80]
        res = run_backtest(prices, lambda p: 0.0)
        self.assertAlmostEqual(res.total_return, 0.0, places=9)
        self.assertAlmostEqual(res.max_drawdown, 0.0, places=9)

    def test_max_drawdown(self):
        equity = [1.0, 1.2, 0.9, 1.1]  # peak 1.2 -> trough 0.9 = -25%
        self.assertAlmostEqual(max_drawdown(equity), -0.25, places=9)

    def test_transaction_costs_reduce_return(self):
        prices = [100, 101, 100, 101, 100, 101]
        flip = lambda p: 1.0 if len(p) % 2 == 0 else 0.0  # churn every day
        free = run_backtest(prices, flip, cost_per_turn=0.0)
        costly = run_backtest(prices, flip, cost_per_turn=0.01)
        self.assertLess(costly.total_return, free.total_return)

    def test_sharpe_zero_for_constant_returns(self):
        # Constant returns -> zero volatility -> Sharpe defined as 0 here.
        self.assertEqual(sharpe_ratio([0.01, 0.01, 0.01]), 0.0)

    def test_short_series_raises(self):
        with self.assertRaises(ValueError):
            run_backtest([100, 101], buy_and_hold)


if __name__ == "__main__":
    unittest.main()
