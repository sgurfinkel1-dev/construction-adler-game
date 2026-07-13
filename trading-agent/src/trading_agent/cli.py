"""Command-line entrypoint.

    python -m trading_agent monitor  --portfolio portfolio.example.csv
    python -m trading_agent backtest --symbol demo --strategy sma

By default everything runs offline against data/. Pass --live to use yfinance
if it is installed. This tool is read-only and never trades.
"""

from __future__ import annotations

import argparse
import os

from .backtest import buy_and_hold, run_backtest, sma_crossover
from .data import get_provider
from .monitor import build_report, format_report
from .portfolio import Portfolio

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")


def cmd_monitor(args) -> int:
    provider = get_provider(prefer_live=args.live, data_dir=DATA_DIR)
    portfolio = Portfolio.from_csv(args.portfolio)
    report = build_report(portfolio, spot_of=lambda s: provider.quote(s).price)
    print(format_report(report))
    return 0


def cmd_backtest(args) -> int:
    provider = get_provider(prefer_live=args.live, data_dir=DATA_DIR)
    prices = provider.history(args.symbol)

    if args.strategy == "hold":
        strat = buy_and_hold
    elif args.strategy == "sma":
        strat = sma_crossover(args.fast, args.slow)
    else:
        raise SystemExit(f"unknown strategy: {args.strategy}")

    result = run_backtest(prices, strat, rf_annual=args.rf, cost_per_turn=args.cost)
    bench = run_backtest(prices, buy_and_hold, rf_annual=args.rf)

    print(f"Symbol: {args.symbol}  Strategy: {args.strategy}")
    print(f"  strategy : {result.summary()}")
    print(f"  buy&hold : {bench.summary()}")
    edge = result.total_return - bench.total_return
    print(f"  edge vs hold: {edge * 100:+.1f}%  "
          f"(a strategy must clear buy&hold AND its risk to be worth it)")
    print("\nBacktest only. Past performance does not predict future results.")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="trading_agent", description=__doc__)
    parser.add_argument("--live", action="store_true",
                        help="use yfinance if installed (default: offline data/)")
    sub = parser.add_subparsers(dest="command", required=True)

    m = sub.add_parser("monitor", help="daily read-only portfolio report")
    m.add_argument("--portfolio", required=True, help="positions CSV")
    m.set_defaults(func=cmd_monitor)

    b = sub.add_parser("backtest", help="backtest a strategy vs buy & hold")
    b.add_argument("--symbol", required=True)
    b.add_argument("--strategy", default="sma", choices=["sma", "hold"])
    b.add_argument("--fast", type=int, default=20)
    b.add_argument("--slow", type=int, default=50)
    b.add_argument("--rf", type=float, default=0.0, help="annual risk-free rate")
    b.add_argument("--cost", type=float, default=0.0005,
                   help="per-turn transaction cost (fraction of notional)")
    b.set_defaults(func=cmd_backtest)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
