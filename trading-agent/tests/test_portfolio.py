import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trading_agent.monitor import build_report  # noqa: E402
from trading_agent.portfolio import Portfolio, Position  # noqa: E402


class TestPortfolio(unittest.TestCase):
    def test_share_pnl(self):
        p = Position("ABC", "share", quantity=100, entry_price=50.0)
        # +$5/share on 100 shares = +$500
        self.assertAlmostEqual(p.pnl(55.0, date.today()), 500.0, places=6)

    def test_option_multiplier(self):
        p = Position(
            "ABC", "call", quantity=2, entry_price=1.00,
            strike=100, expiry=date(2099, 1, 1), iv=0.3,
        )
        # cost basis = premium * contracts * 100
        self.assertAlmostEqual(p.cost_basis(), 2 * 1.00 * 100, places=6)

    def test_load_example_csv_and_report(self):
        example = os.path.join(
            os.path.dirname(__file__), "..", "portfolio.example.csv"
        )
        pf = Portfolio.from_csv(example)
        self.assertTrue(len(pf.positions) >= 1)
        spots = {"HIMS": 58.0, "NOK": 4.85, "NOW": 940.0}
        report = build_report(pf, spot_of=lambda s: spots[s], as_of=date(2026, 1, 1))
        # Totals should equal the sum of the rows.
        self.assertAlmostEqual(
            report.total_value,
            sum(r.market_value for r in report.rows),
            places=6,
        )

    def test_stop_alert_fires(self):
        p = Position("ABC", "share", quantity=10, entry_price=50.0, stop=45.0)
        pf = Portfolio([p])
        report = build_report(pf, spot_of=lambda s: 44.0, as_of=date(2026, 1, 1))
        alerts = report.rows[0].alerts
        self.assertTrue(any("STOP" in a for a in alerts))


if __name__ == "__main__":
    unittest.main()
