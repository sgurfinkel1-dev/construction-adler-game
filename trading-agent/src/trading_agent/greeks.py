"""Black-Scholes option pricing and Greeks, computed locally.

Free data sources (e.g. Yahoo Finance) don't return Greeks, so we compute them
here. Units are documented per-function. All rates/vols are annualized decimals
(0.05 == 5%), time is in years.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SQRT_2PI = math.sqrt(2.0 * math.pi)


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / SQRT_2PI


def _norm_cdf(x: float) -> float:
    # Standard normal CDF via the error function (stdlib, no scipy needed).
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


@dataclass(frozen=True)
class Greeks:
    price: float
    delta: float
    gamma: float
    vega: float   # per +1.00 (100 vol points) change in IV
    theta: float  # per year (divide by 365 for per-calendar-day)
    rho: float    # per +1.00 change in rate


def _d1_d2(S, K, T, r, sigma, q):
    vsqrt = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / vsqrt
    d2 = d1 - vsqrt
    return d1, d2


def black_scholes(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    kind: str = "call",
    q: float = 0.0,
) -> Greeks:
    """Price + Greeks for a European option.

    S: spot, K: strike, T: years to expiry, r: risk-free rate,
    sigma: implied vol, kind: "call"|"put", q: continuous dividend yield.
    """
    kind = kind.lower()
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'")

    # At/after expiry, or degenerate vol: value is intrinsic, Greeks collapse.
    if T <= 0 or sigma <= 0:
        if kind == "call":
            intrinsic = max(S - K, 0.0)
            delta = 1.0 if S > K else 0.0
        else:
            intrinsic = max(K - S, 0.0)
            delta = -1.0 if S < K else 0.0
        return Greeks(intrinsic, delta, 0.0, 0.0, 0.0, 0.0)

    d1, d2 = _d1_d2(S, K, T, r, sigma, q)
    disc_r = math.exp(-r * T)
    disc_q = math.exp(-q * T)
    pdf_d1 = _norm_pdf(d1)

    gamma = disc_q * pdf_d1 / (S * sigma * math.sqrt(T))
    vega = S * disc_q * pdf_d1 * math.sqrt(T)

    if kind == "call":
        price = S * disc_q * _norm_cdf(d1) - K * disc_r * _norm_cdf(d2)
        delta = disc_q * _norm_cdf(d1)
        theta = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * math.sqrt(T))
            - r * K * disc_r * _norm_cdf(d2)
            + q * S * disc_q * _norm_cdf(d1)
        )
        rho = K * T * disc_r * _norm_cdf(d2)
    else:
        price = K * disc_r * _norm_cdf(-d2) - S * disc_q * _norm_cdf(-d1)
        delta = -disc_q * _norm_cdf(-d1)
        theta = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * math.sqrt(T))
            + r * K * disc_r * _norm_cdf(-d2)
            - q * S * disc_q * _norm_cdf(-d1)
        )
        rho = -K * T * disc_r * _norm_cdf(-d2)

    return Greeks(price=price, delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho)


def implied_vol(
    target_price: float,
    S: float,
    K: float,
    T: float,
    r: float,
    kind: str = "call",
    q: float = 0.0,
    tol: float = 1e-6,
    max_iter: int = 100,
) -> float | None:
    """Back out IV from a market price via bisection. Returns None if no root."""
    if T <= 0:
        return None
    lo, hi = 1e-4, 5.0
    p_lo = black_scholes(S, K, T, r, lo, kind, q).price - target_price
    p_hi = black_scholes(S, K, T, r, hi, kind, q).price - target_price
    if p_lo * p_hi > 0:
        return None  # target outside representable range
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        p_mid = black_scholes(S, K, T, r, mid, kind, q).price - target_price
        if abs(p_mid) < tol:
            return mid
        if p_lo * p_mid < 0:
            hi = mid
        else:
            lo, p_lo = mid, p_mid
    return 0.5 * (lo + hi)
