# trading-agent

A small, dependency-free **read-only** portfolio monitor and **backtesting
harness** in Python. It's the software half of the "use an LLM as a research
analyst + build a daily monitoring dashboard" workflow — rebuilt so that any
strategy produces honest, out-of-sample numbers instead of a single good month.

> ⚠️ **Not investment advice. This tool never places orders.** It reads market
> data, values a portfolio, and runs backtests. Nothing here is a
> recommendation to buy, sell, or hold anything. Past backtest performance does
> not predict future results. Options involve leverage and can go to zero.
> You are responsible for your own decisions.

## Why this exists

The inspiration was a video claiming +155% in one month letting an LLM pick
trades. That's **one leveraged month in a favorable market from someone selling
a course** — not evidence a strategy works. This project keeps the genuinely
useful parts (a cheap daily monitor, disciplined position tracking, local Greeks
for options) and adds the part the hype skips: a backtester that reports
**max drawdown and Sharpe**, and always compares against **buy & hold** — the
benchmark any strategy must beat *after* costs and risk to be worth running.

## Design choices

- **Zero dependencies.** Pure Python standard library, so it runs and its tests
  pass with no `pip install`. Optional `yfinance` enables live quotes (`--live`).
- **Read-only by construction.** There is no broker integration and no order
  code anywhere. Start on paper; keep a human in the loop.
- **No look-ahead in backtests.** On day *t* the strategy sees prices only up to
  *t*; the position it chooses earns day *t+1*'s return.
- **Local Greeks.** Free feeds don't return Greeks, so `greeks.py` computes
  Black-Scholes price/delta/gamma/theta/vega/rho and can back out implied vol.

## Layout

```
trading-agent/
├── src/trading_agent/
│   ├── greeks.py      # Black-Scholes pricing + Greeks + implied vol
│   ├── backtest.py    # backtest engine + metrics + reference strategies
│   ├── data.py        # OfflineProvider (CSV) / LiveProvider (yfinance)
│   ├── portfolio.py   # positions, mark-to-market, P&L, exposures
│   ├── monitor.py     # daily read-only report + mechanical alerts
│   └── cli.py         # `python -m trading_agent ...`
├── data/              # offline quotes + sample price history
├── portfolio.example.csv
└── tests/             # unittest, no third-party deps
```

## Quick start

```bash
cd trading-agent

# Run the test suite (pure stdlib, no install needed)
python -m unittest discover -s tests -v

# Daily monitor on the example book (offline data)
PYTHONPATH=src python -m trading_agent monitor --portfolio portfolio.example.csv

# Backtest an SMA-crossover strategy vs buy & hold on the demo series
PYTHONPATH=src python -m trading_agent backtest --symbol demo --strategy sma
```

### Using your own positions

Copy `portfolio.example.csv` to `portfolio.csv` (gitignored) and edit it. Schema:

| column      | shares            | options                                  |
|-------------|-------------------|------------------------------------------|
| `kind`      | `share`           | `call` / `put`                           |
| `quantity`  | # shares          | # contracts (×100)                       |
| `entry_price` | price/share     | premium/contract                         |
| `strike`/`expiry`/`iv` | blank    | required (expiry = `YYYY-MM-DD`)         |
| `target`/`stop` | optional underlying-price levels for alerts             |

### Live data (optional)

```bash
pip install yfinance
PYTHONPATH=src python -m trading_agent monitor --portfolio portfolio.csv --live
```

Yahoo Finance is fine for end-of-day marks; for intraday or serious options
work use a paid feed (FMP, Polygon) — swap in a provider in `data.py`.

## Where the LLM fits (and where it doesn't)

An LLM is useful as a **research assistant and summarizer**: drafting a strategy
spec, screening candidates, condensing daily news. It has **no informational
edge** on public markets and can hallucinate — so anything it proposes should be
expressed as rules and run through `backtest.py` before you trust it, and it
must never place orders unattended. This repo deliberately keeps the
decision-making mechanical and the human in the loop.

## Roadmap ideas

- Snapshot storage to detect newly-listed strikes/expiries day over day.
- A macro gate (VIX / breadth / credit spreads) as a risk overlay.
- Walk-forward and Monte-Carlo backtests to stress-test robustness.
- Optional Telegram/iMessage push of the morning report.
