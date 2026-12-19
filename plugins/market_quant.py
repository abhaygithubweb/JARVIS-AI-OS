"""
=========================================
JARVIS v15 - Institutional Quant & Saving Investment Engine
Implements Multi-Factor Momentum, Mean Reversion (Z-Score),
VWAP/Volume Surge & ATR Position Sizing for NSE/BSE Stocks.
Author : Abhay Singh
=========================================
"""

from __future__ import annotations
import numpy as np
import pandas as pd

try:
    import yfinance as yf
    YF_AVAILABLE = True
except ImportError:
    YF_AVAILABLE = False


# Common Indian NSE ticker shortcuts
TICKER_ALIASES = {
    "nifty": "^NSEI",
    "banknifty": "^NSEBANK",
    "niftybees": "NIFTYBEES.NS",
    "goldbees": "GOLDBEES.NS",
    "reliance": "RELIANCE.NS",
    "tcs": "TCS.NS",
    "hdfc": "HDFCBANK.NS",
    "hdfcbank": "HDFCBANK.NS",
    "icici": "ICICIBANK.NS",
    "infy": "INFY.NS",
    "infosys": "INFY.NS",
    "sbi": "SBIN.NS",
    "tatamotors": "TATAMOTORS.NS",
    "itc": "ITC.NS",
    "bhartiartl": "BHARTIARTL.NS",
    "airtel": "BHARTIARTL.NS",
    "larsen": "LT.NS",
    "lt": "LT.NS",
}

WATCHLIST = [
    "NIFTYBEES.NS", "GOLDBEES.NS", "RELIANCE.NS", "TCS.NS",
    "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "SBIN.NS",
    "ITC.NS", "BHARTIARTL.NS", "LT.NS", "TATAMOTORS.NS"
]


def _resolve_ticker(raw: str) -> str:
    clean = raw.strip().lower().replace(" ", "")
    if clean in TICKER_ALIASES:
        return TICKER_ALIASES[clean]
    upper = raw.strip().upper()
    if not upper.endswith((".NS", ".BO")) and not upper.startswith("^"):
        return f"{upper}.NS"
    return upper


def _compute_metrics(df: pd.DataFrame) -> dict:
    close = df["Close"].squeeze()
    high = df["High"].squeeze()
    low = df["Low"].squeeze()
    volume = df["Volume"].squeeze()

    price = float(close.iloc[-1])
    ema50 = float(close.ewm(span=50, adjust=False).mean().iloc[-1])
    ema200 = float(close.ewm(span=200, adjust=False).mean().iloc[-1])

    # RSI (14)
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = float((100 - (100 / (1 + rs))).iloc[-1])

    # Statistical Z-Score (20-day Mean Reversion)
    mean20 = close.rolling(20).mean().iloc[-1]
    std20 = close.rolling(20).std().iloc[-1]
    z_score = float((price - mean20) / std20) if std20 and std20 > 0 else 0.0

    # ATR (14) for Institutional Volatility Stop-Loss
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)
    atr = float(tr.rolling(14).mean().iloc[-1])

    # Volume Surge vs 20-day average
    avg_vol = float(volume.rolling(20).mean().iloc[-1])
    cur_vol = float(volume.iloc[-1])
    vol_ratio = round(cur_vol / avg_vol, 2) if avg_vol > 0 else 1.0

    # Institutional Multi-Factor Score (0 to 100)
    score = 50
    if price > ema200:
        score += 18  # Long-term institutional uptrend
    else:
        score -= 15

    if price > ema50:
        score += 10

    # Pullback / Value Zone inside uptrend (where smart money accumulates)
    if price > ema200 and (35 <= rsi <= 52 or z_score <= -0.8):
        score += 15  # High-probability institutional pullback entry
    elif rsi > 72 or z_score > 2.0:
        score -= 12  # Overbought / stretched

    if vol_ratio >= 1.2:
        score += 7   # Institutional volume participation

    score = max(0, min(100, score))
    stop_loss = round(price - (2.0 * atr), 2)
    target = round(price + (4.0 * atr), 2)  # 1:2 Risk-to-Reward

    if score >= 72:
        verdict = "STRONG ACCUMULATE (Institutional Uptrend + Pullback/Momentum)"
    elif score >= 58:
        verdict = "MODERATE BUY / SIP ZONE"
    elif score >= 42:
        verdict = "NEUTRAL / WAIT FOR DIP"
    else:
        verdict = "AVOID / DOWNTREND REGIME"

    return {
        "price": round(price, 2),
        "ema50": round(ema50, 2),
        "ema200": round(ema200, 2),
        "rsi": round(rsi, 1),
        "z_score": round(z_score, 2),
        "atr": round(atr, 2),
        "vol_ratio": vol_ratio,
        "score": score,
        "stop_loss": stop_loss,
        "target": target,
        "verdict": verdict,
    }


def analyze_stock(symbol_arg: str = ""):
    if not YF_AVAILABLE:
        return "yfinance library not installed, sir. Run: pip install yfinance pandas numpy"

    raw = symbol_arg.strip() or "NIFTYBEES"
    ticker = _resolve_ticker(raw)

    try:
        df = yf.download(ticker, period="1y", interval="1d", progress=False)
        if df is None or len(df) < 60:
            return f"Insufficient historical data for {ticker}, sir."

        m = _compute_metrics(df)
        return (
            f"Quant Report for {ticker} (Price: ₹{m['price']}):\n"
            f"• Institutional Score: {m['score']}/100 -> {m['verdict']}\n"
            f"• Trend Regime: 50-EMA ₹{m['ema50']} | 200-EMA ₹{m['ema200']}\n"
            f"• Mean Reversion & Momentum: RSI {m['rsi']} | Z-Score {m['z_score']} | Vol {m['vol_ratio']}x\n"
            f"• ATR Risk Levels: Stop-Loss ₹{m['stop_loss']} | Target (1:2 R:R) ₹{m['target']}"
        )
    except Exception as e:
        return f"Market analysis error for {ticker}: {e}"


def scan_best_opportunities():
    """Scans top liquid NSE Bluechips & ETFs for institutional-grade setups."""
    if not YF_AVAILABLE:
        return "yfinance library missing, sir."

    results = []
    for sym in WATCHLIST:
        try:
            df = yf.download(sym, period="1y", interval="1d", progress=False)
            if df is not None and len(df) >= 60:
                m = _compute_metrics(df)
                results.append((m["score"], sym, m))
        except Exception:
            continue

    if not results:
        return "Unable to fetch NSE market feed at the moment, sir."

    results.sort(key=lambda x: x[0], reverse=True)
    top = results[:4]
    lines = [
        f"{i}. {sym} (₹{m['price']}) — Score: {score}/100 | RSI: {m['rsi']} | SL: ₹{m['stop_loss']} | {m['verdict']}"
        for i, (score, sym, m) in enumerate(top, start=1)
    ]
    return "Top Institutional Setups Today (NSE):\n" + "\n".join(lines)


def saving_investment_plan(arg: str = ""):
    """
    Calculates exact position size & safe saving allocation using the 1.5% Institutional Risk Rule.
    Usage: invest plan 10000 reliance  OR  position size 15000 hdfcbank
    """
    parts = arg.strip().split()
    if not parts or not parts[0].replace(".", "", 1).isdigit():
        return "Specify your saving capital and optional stock, sir. Example: invest plan 10000 reliance"

    capital = float(parts[0])
    ticker = _resolve_ticker(parts[1]) if len(parts) > 1 else "NIFTYBEES.NS"

    # Safe Core-Satellite Split for Personal Savings
    core_etf = round(capital * 0.60, 2)       # 60% Index/Gold ETFs (Low volatility compounding)
    swing_capital = round(capital * 0.30, 2)  # 30% High-score Bluechip Swing/Momentum
    cash_reserve = round(capital * 0.10, 2)   # 10% Liquid Dip Reserve

    if not YF_AVAILABLE:
        return (
            f"Capital Allocation for ₹{capital:,.0f}: "
            f"60% Index/Gold ETFs (₹{core_etf:,.0f}), 30% Bluechip Stocks (₹{swing_capital:,.0f}), 10% Cash Reserve (₹{cash_reserve:,.0f})."
        )

    try:
        df = yf.download(ticker, period="1y", interval="1d", progress=False)
        m = _compute_metrics(df)
        risk_per_share = max(1.0, m["price"] - m["stop_loss"])
        max_risk_rupees = capital * 0.015  # Never risk more than 1.5% of total savings on one trade
        safe_qty = max(1, int(min(swing_capital // m["price"], max_risk_rupees // risk_per_share)))
        invest_amt = round(safe_qty * m["price"], 2)

        return (
            f"Institutional Saving Plan for ₹{capital:,.0f} (Target: {ticker} @ ₹{m['price']}):\n"
            f"• Safe Portfolio Split: ₹{core_etf:,.0f} in NIFTYBEES/GOLDBEES | ₹{swing_capital:,.0f} Active Stocks | ₹{cash_reserve:,.0f} Cash Buffer\n"
            f"• 1.5% Risk-Sized Position in {ticker}: Buy {safe_qty} share(s) (₹{invest_amt:,.0f})\n"
            f"• Hard Stop-Loss: ₹{m['stop_loss']} (Max loss capped at ₹{round(safe_qty * risk_per_share, 2)}) | Target: ₹{m['target']}"
        )
    except Exception as e:
        return f"Position sizing calculation error: {e}"


def register(router):
    router.register("analyze stock", analyze_stock, prefix=True)
    router.register("stock analysis", analyze_stock, prefix=True)
    router.register("quant scan", scan_best_opportunities)
    router.register("scan market", scan_best_opportunities)
    router.register("best stocks", scan_best_opportunities)
    router.register("invest plan", saving_investment_plan, prefix=True)
    router.register("position size", saving_investment_plan, prefix=True)
