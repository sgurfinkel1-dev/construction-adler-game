"""Pluggable market-data access.

Default provider reads local CSVs so everything works offline with zero
dependencies. If `yfinance` is installed, LiveProvider fetches real quotes.
Neither provider ever places orders — this module only reads.
"""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass


@dataclass
class Quote:
    symbol: str
    price: float


class OfflineProvider:
    """Reads a snapshot CSV: columns `symbol,price`.

    Also serves historical price series from data/<symbol>.csv (columns
    `date,close`) for backtests.
    """

    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self._snapshot: dict[str, float] = {}
        snap = os.path.join(data_dir, "quotes.csv")
        if os.path.exists(snap):
            with open(snap, newline="") as f:
                for row in csv.DictReader(f):
                    self._snapshot[row["symbol"].upper()] = float(row["price"])

    def quote(self, symbol: str) -> Quote:
        sym = symbol.upper()
        if sym not in self._snapshot:
            raise KeyError(f"no offline quote for {sym}; add it to data/quotes.csv")
        return Quote(sym, self._snapshot[sym])

    def history(self, symbol: str) -> list[float]:
        path = os.path.join(self.data_dir, f"{symbol.lower()}.csv")
        if not os.path.exists(path):
            raise KeyError(f"no history file at {path}")
        closes = []
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                closes.append(float(row["close"]))
        return closes


class LiveProvider:
    """Uses yfinance if available. Import is lazy so the package works without it."""

    def __init__(self):
        try:
            import yfinance  # noqa: F401
        except ImportError as e:  # pragma: no cover - depends on environment
            raise RuntimeError(
                "LiveProvider needs yfinance: pip install yfinance"
            ) from e

    def quote(self, symbol: str) -> Quote:  # pragma: no cover - network
        import yfinance as yf

        t = yf.Ticker(symbol)
        px = t.fast_info.get("last_price") or t.history(period="1d")["Close"].iloc[-1]
        return Quote(symbol.upper(), float(px))

    def history(self, symbol: str, period: str = "2y") -> list[float]:  # pragma: no cover
        import yfinance as yf

        hist = yf.Ticker(symbol).history(period=period)
        return [float(x) for x in hist["Close"].tolist()]


def get_provider(prefer_live: bool, data_dir: str):
    """Return LiveProvider when asked and available, else OfflineProvider."""
    if prefer_live:
        try:
            return LiveProvider()
        except RuntimeError:
            pass
    return OfflineProvider(data_dir)
