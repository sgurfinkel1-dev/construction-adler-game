"""Portfolio model: positions, mark-to-market, P&L, and exposures.

Supports stock shares and (European-style) single-leg options. Options are
valued with the local Black-Scholes model in greeks.py, so we can show P&L,
delta exposure, and theta bleed without a paid options feed.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import date, datetime

from .greeks import Greeks, black_scholes


def _years_to(expiry: date, today: date) -> float:
    return max((expiry - today).days, 0) / 365.0


@dataclass
class Position:
    symbol: str
    kind: str          # "share" | "call" | "put"
    quantity: float    # shares, or contracts (x100 multiplier for options)
    entry_price: float # per share, or per-contract option premium
    target: float | None = None
    stop: float | None = None
    # Options only:
    strike: float | None = None
    expiry: date | None = None
    iv: float | None = None  # implied vol used to mark the option

    @property
    def multiplier(self) -> int:
        return 100 if self.kind in ("call", "put") else 1

    def mark(self, spot: float, today: date, r: float = 0.04) -> Greeks:
        if self.kind == "share":
            return Greeks(spot, 1.0, 0.0, 0.0, 0.0, 0.0)
        T = _years_to(self.expiry, today)
        return black_scholes(spot, self.strike, T, r, self.iv or 0.0, self.kind)

    def market_value(self, spot: float, today: date, r: float = 0.04) -> float:
        return self.mark(spot, today, r).price * self.quantity * self.multiplier

    def cost_basis(self) -> float:
        return self.entry_price * self.quantity * self.multiplier

    def pnl(self, spot: float, today: date, r: float = 0.04) -> float:
        return self.market_value(spot, today, r) - self.cost_basis()


@dataclass
class Portfolio:
    positions: list[Position] = field(default_factory=list)

    @classmethod
    def from_csv(cls, path: str) -> "Portfolio":
        """Load positions. See portfolio.example.csv for the schema."""
        positions: list[Position] = []
        with open(path, newline="") as f:
            # Skip leading '#' comment lines so the header row parses correctly.
            lines = [ln for ln in f if not ln.lstrip().startswith("#")]
            for row in csv.DictReader(lines):
                if not row.get("symbol") or row["symbol"].startswith("#"):
                    continue

                def num(key):
                    v = row.get(key, "").strip()
                    return float(v) if v else None

                expiry = None
                if row.get("expiry", "").strip():
                    expiry = datetime.strptime(row["expiry"].strip(), "%Y-%m-%d").date()

                positions.append(
                    Position(
                        symbol=row["symbol"].strip().upper(),
                        kind=row["kind"].strip().lower(),
                        quantity=float(row["quantity"]),
                        entry_price=float(row["entry_price"]),
                        target=num("target"),
                        stop=num("stop"),
                        strike=num("strike"),
                        expiry=expiry,
                        iv=num("iv"),
                    )
                )
        return cls(positions)
