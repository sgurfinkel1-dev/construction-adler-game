"""Daily read-only monitor.

Produces the one-screen morning report described in the workflow: per-position
P&L, distance to target/stop, and (for options) theta bleed. It only reads
data and prints a report — it NEVER places or suggests live orders, and the
alerts are mechanical facts ("price crossed your stop"), not advice.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .portfolio import Portfolio, Position


@dataclass
class PositionReport:
    position: Position
    spot: float
    market_value: float
    pnl: float
    pnl_pct: float
    theta_day: float           # $ decay per calendar day (options)
    delta_exposure: float      # share-equivalent delta
    alerts: list[str]


@dataclass
class MonitorReport:
    as_of: date
    rows: list[PositionReport]
    total_cost: float
    total_value: float

    @property
    def total_pnl(self) -> float:
        return self.total_value - self.total_cost

    @property
    def total_pnl_pct(self) -> float:
        return (self.total_pnl / self.total_cost) if self.total_cost else 0.0


def _position_alerts(pos: Position, spot: float) -> list[str]:
    alerts: list[str] = []
    # Targets/stops are compared on the underlying spot for clarity.
    if pos.target is not None and spot >= pos.target:
        alerts.append(f"TARGET hit: {spot:.2f} >= {pos.target:.2f}")
    if pos.stop is not None and spot <= pos.stop:
        alerts.append(f"STOP hit: {spot:.2f} <= {pos.stop:.2f}")
    if pos.kind in ("call", "put") and pos.expiry is not None:
        days = (pos.expiry - date.today()).days
        if days <= 45:
            alerts.append(f"THETA watch: {days} days to expiry (theta accelerates)")
    return alerts


def build_report(
    portfolio: Portfolio,
    spot_of,             # callable: symbol -> spot price
    as_of: date | None = None,
    r: float = 0.04,
) -> MonitorReport:
    today = as_of or date.today()
    rows: list[PositionReport] = []
    total_cost = 0.0
    total_value = 0.0

    for pos in portfolio.positions:
        spot = spot_of(pos.symbol)
        g = pos.mark(spot, today, r)
        mv = g.price * pos.quantity * pos.multiplier
        cost = pos.cost_basis()
        pnl = mv - cost
        theta_day = g.theta / 365.0 * pos.quantity * pos.multiplier
        delta_exposure = g.delta * pos.quantity * pos.multiplier

        total_cost += cost
        total_value += mv
        rows.append(
            PositionReport(
                position=pos,
                spot=spot,
                market_value=mv,
                pnl=pnl,
                pnl_pct=(pnl / cost) if cost else 0.0,
                theta_day=theta_day,
                delta_exposure=delta_exposure,
                alerts=_position_alerts(pos, spot),
            )
        )

    return MonitorReport(today, rows, total_cost, total_value)


def format_report(report: MonitorReport) -> str:
    lines = []
    lines.append(f"Daily monitor — {report.as_of.isoformat()}")
    lines.append("=" * 72)
    header = f"{'SYMBOL':<8}{'KIND':<6}{'SPOT':>9}{'VALUE':>12}{'P&L':>12}{'P&L%':>8}{'THETA/d':>10}"
    lines.append(header)
    lines.append("-" * 72)
    for row in report.rows:
        lines.append(
            f"{row.position.symbol:<8}{row.position.kind:<6}"
            f"{row.spot:>9.2f}{row.market_value:>12.0f}"
            f"{row.pnl:>+12.0f}{row.pnl_pct * 100:>+7.1f}%"
            f"{row.theta_day:>+10.1f}"
        )
    lines.append("-" * 72)
    lines.append(
        f"{'TOTAL':<8}{'':<6}{'':>9}{report.total_value:>12.0f}"
        f"{report.total_pnl:>+12.0f}{report.total_pnl_pct * 100:>+7.1f}%"
    )
    alerts = [(r.position.symbol, a) for r in report.rows for a in r.alerts]
    if alerts:
        lines.append("")
        lines.append("ALERTS")
        for sym, a in alerts:
            lines.append(f"  [{sym}] {a}")
    lines.append("")
    lines.append("Read-only report. No orders placed. Not investment advice.")
    return "\n".join(lines)
