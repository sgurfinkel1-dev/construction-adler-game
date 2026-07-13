"""A small, honest backtesting harness.

The whole point of this module is to replace "it made money last month" with
out-of-sample numbers: total return, CAGR, volatility, Sharpe, and max
drawdown. A strategy is just a callable that, given the history so far, returns
a target exposure in [-1, 1] (fraction of equity, negative == short).

No look-ahead: on day t the strategy only sees prices up to and including t,
and the resulting position earns day t+1's return.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence

# A strategy sees the price series up to "today" and returns target weight.
Strategy = Callable[[Sequence[float]], float]

TRADING_DAYS = 252


@dataclass
class BacktestResult:
    equity_curve: list[float]
    daily_returns: list[float]
    total_return: float
    cagr: float
    volatility: float       # annualized
    sharpe: float           # annualized, rf=0 unless supplied
    max_drawdown: float     # negative number, e.g. -0.23
    n_days: int

    def summary(self) -> str:
        return (
            f"days={self.n_days}  "
            f"total={self.total_return * 100:+.1f}%  "
            f"CAGR={self.cagr * 100:+.1f}%  "
            f"vol={self.volatility * 100:.1f}%  "
            f"Sharpe={self.sharpe:.2f}  "
            f"maxDD={self.max_drawdown * 100:.1f}%"
        )


def _returns_from_prices(prices: Sequence[float]) -> list[float]:
    out = []
    for a, b in zip(prices, prices[1:]):
        out.append(b / a - 1.0)
    return out


def max_drawdown(equity: Sequence[float]) -> float:
    peak = equity[0]
    worst = 0.0
    for v in equity:
        if v > peak:
            peak = v
        dd = v / peak - 1.0
        if dd < worst:
            worst = dd
    return worst


def sharpe_ratio(daily_returns: Sequence[float], rf_annual: float = 0.0) -> float:
    if len(daily_returns) < 2:
        return 0.0
    rf_daily = rf_annual / TRADING_DAYS
    excess = [r - rf_daily for r in daily_returns]
    mean = sum(excess) / len(excess)
    var = sum((r - mean) ** 2 for r in excess) / (len(excess) - 1)
    std = math.sqrt(var)
    if std == 0:
        return 0.0
    return (mean / std) * math.sqrt(TRADING_DAYS)


def run_backtest(
    prices: Sequence[float],
    strategy: Strategy,
    rf_annual: float = 0.0,
    cost_per_turn: float = 0.0,
) -> BacktestResult:
    """Backtest a single-asset strategy.

    prices: daily close series (len N).
    strategy: maps prices[:t+1] -> target weight in [-1, 1].
    cost_per_turn: transaction cost as a fraction of traded notional, charged on
        the change in weight each day (models fees + slippage crudely).
    """
    if len(prices) < 3:
        raise ValueError("need at least 3 price points to backtest")

    asset_returns = _returns_from_prices(prices)
    equity = [1.0]
    strat_returns: list[float] = []
    prev_weight = 0.0

    # Decide weight from prices[:t+1]; earn prices[t+1]'s return.
    for t in range(len(prices) - 1):
        weight = max(-1.0, min(1.0, strategy(prices[: t + 1])))
        turnover = abs(weight - prev_weight)
        gross = weight * asset_returns[t]
        net = gross - cost_per_turn * turnover
        strat_returns.append(net)
        equity.append(equity[-1] * (1.0 + net))
        prev_weight = weight

    total_return = equity[-1] - 1.0
    n = len(strat_returns)
    years = n / TRADING_DAYS
    cagr = (equity[-1]) ** (1.0 / years) - 1.0 if years > 0 else 0.0

    mean = sum(strat_returns) / n if n else 0.0
    var = sum((r - mean) ** 2 for r in strat_returns) / (n - 1) if n > 1 else 0.0
    vol = math.sqrt(var) * math.sqrt(TRADING_DAYS)

    return BacktestResult(
        equity_curve=equity,
        daily_returns=strat_returns,
        total_return=total_return,
        cagr=cagr,
        volatility=vol,
        sharpe=sharpe_ratio(strat_returns, rf_annual),
        max_drawdown=max_drawdown(equity),
        n_days=n,
    )


# ---- A few reference strategies to compare any idea against ----

def buy_and_hold(_prices: Sequence[float]) -> float:
    """The benchmark every strategy must beat to be worth the risk."""
    return 1.0


def sma_crossover(fast: int = 20, slow: int = 50) -> Strategy:
    """Long when fast SMA > slow SMA, else flat. Classic trend-follow baseline."""
    def strat(prices: Sequence[float]) -> float:
        if len(prices) < slow:
            return 0.0
        fast_ma = sum(prices[-fast:]) / fast
        slow_ma = sum(prices[-slow:]) / slow
        return 1.0 if fast_ma > slow_ma else 0.0
    return strat
