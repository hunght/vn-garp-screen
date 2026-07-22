"""Throwaway regime-overlay backtest (ADR 0001/0002).

Compares, on identical 10M VND/month DCA cash flows:
  A0        DCA + hold (benchmark, never sells)
  MA30/MA40 weekly close vs 30/40-week MA on VNINDEX -> hold when above, cash when below
  DON26/13  symmetric Donchian range break on VNINDEX weekly (mechanised "gãy khỏi range")

Signal is always computed on VNINDEX (the "nhìn vnindex" method); the traded
instrument is either VNINDEX itself (long proxy) or the E1VFVN30 ETF (real, 2018+).

Costs: buy fee 0.15%; sell fee 0.15% + sell tax 0.10% (= 0.25% out).
No lookahead: a day uses the regime of the most recent weekly (Fri) close <= that day.
Prices are scale-invariant here, so we report the multiple (terminal / contributed)
and the delta vs benchmark, which are correct regardless of price units.
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

CACHE = Path(__file__).parent / "data"
CACHE.mkdir(exist_ok=True)

MONTHLY = 10_000_000.0
BUY_FEE = 0.0015
SELL_COST = 0.0025  # 0.15% fee + 0.10% tax


def fetch(symbol: str, start: str, end: str = "2026-07-21") -> pd.DataFrame:
    path = CACHE / f"{symbol}.pkl"
    if path.exists():
        return pd.read_pickle(path)
    from vnstock import Quote

    for attempt in range(5):
        try:
            df = Quote(symbol=symbol, source="VCI").history(
                start=start, end=end, interval="1D"
            )
            df = df[["time", "close"]].copy()
            df["time"] = pd.to_datetime(df["time"])
            df = df.set_index("time").sort_index()
            df.to_pickle(path)
            return df
        except Exception as e:  # noqa: BLE001
            print(f"  fetch {symbol} retry {attempt}: {str(e)[:80]}")
            time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"could not fetch {symbol}")


def weekly_close(daily_close: pd.Series) -> pd.Series:
    return daily_close.resample("W-FRI").last().dropna()


def regime_ma(wc: pd.Series, n: int) -> pd.Series:
    ma = wc.rolling(n).mean()
    reg = wc > ma
    return reg.fillna(True)  # warmup -> invested


def regime_donchian(wc: pd.Series, n: int) -> pd.Series:
    hi = wc.rolling(n).max().shift(1)
    lo = wc.rolling(n).min().shift(1)
    out, state = [], True
    for c, h, l in zip(wc.values, hi.values, lo.values):
        if pd.notna(h) and c >= h:
            state = True
        elif pd.notna(l) and c <= l:
            state = False
        out.append(state)
    return pd.Series(out, index=wc.index)


def to_daily_regime(weekly_reg: pd.Series, daily_index: pd.DatetimeIndex) -> pd.Series:
    # Most recent Fri-close signal <= each day (Fri uses its own close; exec at close).
    return weekly_reg.reindex(daily_index, method="ffill").fillna(True)


def simulate(close: pd.Series, regime: pd.Series):
    cash = units = 0.0
    contributed = 0.0
    sells = 0
    prev_month = None
    equity = []
    for t, price in close.items():
        if prev_month != (t.year, t.month):
            cash += MONTHLY
            contributed += MONTHLY
            prev_month = (t.year, t.month)
        up = bool(regime.loc[t])
        if up:
            if cash > 0:
                units += cash * (1 - BUY_FEE) / price
                cash = 0.0
        else:
            if units > 0:
                cash += units * price * (1 - SELL_COST)
                units = 0.0
                sells += 1
        equity.append(cash + units * price)
    eq = pd.Series(equity, index=close.index)
    terminal = float(eq.iloc[-1])
    peak = eq.cummax()
    max_dd = float(((eq - peak) / peak).min())
    return {
        "terminal": terminal,
        "contributed": contributed,
        "multiple": terminal / contributed,
        "max_dd": max_dd,
        "sells": sells,
    }


def run_block(title: str, close: pd.Series, vni_daily: pd.Series):
    wc = weekly_close(vni_daily)
    strategies = {
        "A0 DCA+hold": pd.Series(True, index=close.index),
        "MA30": to_daily_regime(regime_ma(wc, 30), close.index),
        "MA40": to_daily_regime(regime_ma(wc, 40), close.index),
        "DON26": to_daily_regime(regime_donchian(wc, 26), close.index),
        "DON13": to_daily_regime(regime_donchian(wc, 13), close.index),
    }
    base = simulate(close, strategies["A0 DCA+hold"])["multiple"]
    print(f"\n=== {title} ===")
    print(f"    period {close.index[0].date()} -> {close.index[-1].date()}  "
          f"({(close.index[-1]-close.index[0]).days/365:.1f} yr)")
    print(f"    {'strategy':<12} {'multiple':>9} {'vs A0':>8} {'maxDD':>7} {'sells':>6}")
    for name, reg in strategies.items():
        r = simulate(close, reg)
        delta = (r["multiple"] / base - 1) * 100
        print(f"    {name:<12} {r['multiple']:>9.3f} {delta:>+7.1f}% "
              f"{r['max_dd']*100:>6.1f}% {r['sells']:>6d}")


def main():
    print("Fetching (cached after first run)...")
    vni = fetch("VNINDEX", "2009-01-01")["close"]
    etf = fetch("E1VFVN30", "2018-01-01")["close"]

    run_block("VNINDEX  (long, 2009+)", vni, vni)
    vni_2018 = vni[vni.index >= "2018-07-23"]
    run_block("VNINDEX  (2018+ sub, matches ETF)", vni_2018, vni)
    run_block("E1VFVN30 ETF (real, 2018+)", etf, vni)


if __name__ == "__main__":
    main()
