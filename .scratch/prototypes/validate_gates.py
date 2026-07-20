"""PROTOTYPE — throwaway. Question: do SPEC §5 starting gates return a workable field?

Run:  .venv/bin/python .scratch/prototypes/validate_gates.py

Caches API responses under .scratch/prototypes/cache/ so re-runs are free.
Liquidity uses *today's* total traded value as a stand-in for ADTV (noted in output).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
from vnstock import Fundamental, Listing, Trading

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
CACHE.mkdir(parents=True, exist_ok=True)

# SPEC §5 starting gates
ROE_MIN = 15.0  # %
DE_MAX = 100.0  # debt_to_equity field is percent (27.42 == 0.2742x)
GROWTH_MIN = 10.0  # % / yr, 3-yr CAGR of revenue OR EPS
LIQUIDITY_MIN = 3_000_000_000  # VND / day (today's value proxy)
SHORTLIST_N = 30

FINANCIAL_INDUSTRIES = {
    "Ngân hàng",
    "Bảo hiểm",
    "Chứng khoán",
    "Tài chính khác",
}

SLEEP_S = 5.0  # guest 20 req/min; each call may burn >1 quota unit upstream
RATE_LIMIT_WAIT_S = 25


def _cache_path(kind: str, symbol: str) -> Path:
    return CACHE / f"{kind}_{symbol}.pkl"


def _dedupe_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Income statements sometimes ship duplicate column names (e.g. revenue)."""
    if df is None or df.empty:
        return df
    return df.loc[:, ~df.columns.duplicated()].copy()


def _load_or_fetch(kind: str, symbol: str, fetch_fn, retries: int = 6):
    path = _cache_path(kind, symbol)
    if path.exists():
        return pd.read_pickle(path)

    last_err = None
    for attempt in range(retries):
        time.sleep(SLEEP_S)
        try:
            df = fetch_fn()
            if df is None or (isinstance(df, pd.DataFrame) and df.empty):
                pd.DataFrame().to_pickle(path)
                return pd.DataFrame()
            df = _dedupe_columns(df)
            df.to_pickle(path)
            return df
        except SystemExit as e:
            # vnai calls sys.exit() on rate limit — catch & wait instead of dying
            last_err = e
            wait = RATE_LIMIT_WAIT_S * (attempt + 1)
            print(f"  rate-limit on {kind}/{symbol}, wait {wait}s (try {attempt+1}/{retries})")
            time.sleep(wait)
        except Exception as e:
            last_err = e
            msg = str(e).lower()
            if "rate limit" in msg or "giới hạn" in msg:
                wait = RATE_LIMIT_WAIT_S * (attempt + 1)
                print(f"  rate-limit on {kind}/{symbol}, wait {wait}s (try {attempt+1}/{retries})")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError(f"failed {kind}/{symbol} after retries: {last_err}")


def universe() -> pd.DataFrame:
    listing = Listing()
    ex = listing.symbols_by_exchange()
    stocks = ex[(ex["type"] == "stock") & (ex["exchange"].isin(["HOSE", "HNX"]))].copy()
    ind = listing.symbols_by_industries()
    stocks = stocks.merge(ind[["symbol", "industry_name"]], on="symbol", how="left")
    return stocks.reset_index(drop=True)


def liquidity_today(symbols: list[str]) -> pd.DataFrame:
    path = CACHE / "price_board_today.json"
    if path.exists():
        age_h = (time.time() - path.stat().st_mtime) / 3600
        if age_h < 12:
            return pd.read_json(path)
    pb = Trading().price_board(symbols)
    pb.to_json(path, orient="records", date_format="iso")
    return pb


def fetch_ratio(symbol: str) -> pd.DataFrame:
    return _load_or_fetch(
        "ratio",
        symbol,
        lambda: Fundamental().equity(symbol).ratio(orient="time_series"),
    )


def fetch_income(symbol: str) -> pd.DataFrame:
    return _load_or_fetch(
        "income",
        symbol,
        lambda: Fundamental()
        .equity(symbol)
        .income_statement(period="year", orient="time_series"),
    )


def fetch_cashflow(symbol: str) -> pd.DataFrame:
    return _load_or_fetch(
        "cashflow",
        symbol,
        lambda: Fundamental()
        .equity(symbol)
        .cash_flow(period="year", orient="time_series"),
    )


def _latest_row(df: pd.DataFrame) -> pd.Series | None:
    if df is None or df.empty:
        return None
    return df.iloc[-1]


def cagr(start: float, end: float, years: float) -> float | None:
    if start is None or end is None or years <= 0:
        return None
    if start <= 0 or end <= 0:
        return None
    return ((end / start) ** (1 / years) - 1) * 100


def growth_metrics(income: pd.DataFrame) -> dict:
    """3-yr-ish CAGR from yearly income (community edition: up to 4 years)."""
    out = {"rev_cagr": None, "eps_cagr": None, "net_profit": None, "n_years": 0}
    if income is None or income.empty:
        return out
    df = income.copy()
    # period may be int or str
    df["period"] = df["period"].astype(str)
    df = df.sort_values("period")
    out["n_years"] = len(df)
    last = df.iloc[-1]
    out["net_profit"] = _num(
        last.get("net_profit")
        or last.get("profit_after_tax_for_shareholders_of_parent_company")
    )

    if len(df) < 2:
        return out

    first = df.iloc[0]
    years = max(len(df) - 1, 1)

    # revenue column can be duplicated; take first match
    rev_cols = [c for c in df.columns if c == "revenue"]
    if rev_cols:
        r0 = _num(first[rev_cols[0]])
        r1 = _num(last[rev_cols[0]])
        out["rev_cagr"] = cagr(r0, r1, years)

    eps0 = _num(first.get("earnings_per_share_vnd"))
    eps1 = _num(last.get("earnings_per_share_vnd"))
    out["eps_cagr"] = cagr(eps0, eps1, years)
    return out


def _num(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def evaluate(symbol: str, industry: str, day_value: float) -> dict:
    is_fin = industry in FINANCIAL_INDUSTRIES
    row = {
        "symbol": symbol,
        "industry": industry,
        "is_financial": is_fin,
        "day_value": day_value,
        "pass_liquidity": day_value >= LIQUIDITY_MIN,
        "pass_roe": False,
        "pass_de": is_fin,  # exempt
        "pass_earnings": False,
        "pass_ocf": is_fin,  # exempt
        "pass_growth": False,
        "roe": None,
        "debt_to_equity": None,
        "pe": None,
        "rev_cagr": None,
        "eps_cagr": None,
        "net_profit": None,
        "ocf": None,
        "peg": None,
        "fail_reason": None,
        "error": None,
    }

    if not row["pass_liquidity"]:
        row["fail_reason"] = "liquidity"
        return row

    try:
        ratio = fetch_ratio(symbol)
        income = fetch_income(symbol)
        cashflow = None if is_fin else fetch_cashflow(symbol)
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {e}"
        row["fail_reason"] = "fetch_error"
        return row

    r = _latest_row(ratio)
    if r is None:
        row["fail_reason"] = "no_ratio"
        return row

    roe = _num(r.get("roe_trailling") if _num(r.get("roe_trailling")) else r.get("roe"))
    # prefer trailing; fall back to period ROE * 4-ish is wrong — use trailing only if present
    roe = _num(r.get("roe_trailling"))
    if roe is None:
        roe = _num(r.get("roe"))
    de = _num(r.get("debt_to_equity"))
    pe = _num(r.get("pe_ratio"))
    row["roe"] = roe
    row["debt_to_equity"] = de
    row["pe"] = pe
    row["pass_roe"] = roe is not None and roe >= ROE_MIN
    if not is_fin:
        row["pass_de"] = de is not None and de <= DE_MAX

    g = growth_metrics(income)
    row["rev_cagr"] = g["rev_cagr"]
    row["eps_cagr"] = g["eps_cagr"]
    row["net_profit"] = g["net_profit"]
    growth = None
    for cand in (g["rev_cagr"], g["eps_cagr"]):
        if cand is not None and (growth is None or cand > growth):
            growth = cand
    row["best_growth"] = growth
    row["pass_growth"] = growth is not None and growth >= GROWTH_MIN
    row["pass_earnings"] = g["net_profit"] is not None and g["net_profit"] > 0

    if not is_fin:
        cf = _latest_row(cashflow) if cashflow is not None else None
        ocf = _num(cf.get("operating_cash_flow")) if cf is not None else None
        row["ocf"] = ocf
        row["pass_ocf"] = ocf is not None and ocf > 0

    if pe is not None and growth is not None and growth > 0:
        row["peg"] = pe / growth

    # fail reason (first gate)
    if not row["pass_roe"]:
        row["fail_reason"] = "roe"
    elif not row["pass_de"]:
        row["fail_reason"] = "debt_equity"
    elif not row["pass_earnings"]:
        row["fail_reason"] = "net_profit"
    elif not row["pass_ocf"]:
        row["fail_reason"] = "ocf"
    elif not row["pass_growth"]:
        row["fail_reason"] = "growth"
    else:
        row["fail_reason"] = None
        row["passed"] = True

    row["passed"] = row["fail_reason"] is None
    return row


def main():
    print("=== PROTOTYPE: validate SPEC §5 gates against vnstock ===\n")
    stocks = universe()
    print(f"Universe HOSE+HNX stocks: {len(stocks)}")

    pb = liquidity_today(stocks["symbol"].tolist())
    merged = stocks.merge(
        pb[["symbol", "total_value", "close_price"]], on="symbol", how="left"
    )
    merged["total_value"] = merged["total_value"].fillna(0)

    liquid = merged[merged["total_value"] >= LIQUIDITY_MIN]
    print(
        f"Liquidity proxy (today ≥ {LIQUIDITY_MIN/1e9:.0f} tỷ VND): {len(liquid)} names"
    )
    print(
        "  (NOTE: one-day traded value, not true ADTV — enough to calibrate gate count)\n"
    )

    # Also evaluate a thin sample of illiquid for funnel — skip to save API calls.
    # Focus API budget on liquid names.
    results = []
    total = len(liquid)
    for i, r in enumerate(liquid.itertuples(index=False), 1):
        print(f"[{i}/{total}] {r.symbol} ...", flush=True)
        results.append(
            evaluate(
                r.symbol,
                getattr(r, "industry_name", None) or "",
                float(r.total_value or 0),
            )
        )

    df = pd.DataFrame(results)
    out_csv = ROOT / "gate_validation_results.csv"
    df.to_csv(out_csv, index=False)

    passed = df[df["passed"] == True]  # noqa: E712
    print("\n========== FUNNEL ==========")
    print(f"Liquid today (≥3 tỷ):     {len(df)}")
    print(f"  pass ROE ≥ {ROE_MIN}%:       {df['pass_roe'].sum()}")
    print(f"  pass D/E ≤ 1 (non-fin): {df['pass_de'].sum()}  (financials auto-pass)")
    print(f"  pass net profit > 0:    {df['pass_earnings'].sum()}")
    print(f"  pass OCF > 0 (non-fin): {df['pass_ocf'].sum()}  (financials auto-pass)")
    print(f"  pass growth ≥ {GROWTH_MIN}%:   {df['pass_growth'].sum()}")
    print(f"PASSED ALL GATES:         {len(passed)}")

    print("\nFail reasons among liquid:")
    print(df["fail_reason"].value_counts(dropna=False).to_string())

    if len(passed):
        ranked = passed.sort_values(
            ["peg", "roe"], ascending=[True, False], na_position="last"
        )
        print(f"\n========== TOP {SHORTLIST_N} BY PEG ==========")
        cols = [
            "symbol",
            "industry",
            "roe",
            "debt_to_equity",
            "pe",
            "best_growth",
            "peg",
            "day_value",
        ]
        print(ranked[cols].head(SHORTLIST_N).to_string(index=False))

        # workable?
        n = len(passed)
        if n < 10:
            verdict = "TOO FEW — loosen a gate (likely growth or ROE)"
        elif n > 80:
            verdict = "TOO MANY — tighten a gate (likely liquidity or ROE)"
        else:
            verdict = "WORKABLE — field size is in the right ballpark for a ~20–30 shortlist"
        print(f"\nVERDICT: {n} survivors → {verdict}")
    else:
        print("\nVERDICT: 0 survivors → gates too tight or data gaps; inspect fail_reason")

    summary = {
        "liquid": int(len(df)),
        "passed": int(len(passed)),
        "fail_reasons": df["fail_reason"].value_counts(dropna=False).to_dict(),
        "gates": {
            "roe_min": ROE_MIN,
            "de_max_pct": DE_MAX,
            "growth_min": GROWTH_MIN,
            "liquidity_min_vnd": LIQUIDITY_MIN,
        },
        "results_csv": str(out_csv),
    }
    (ROOT / "gate_validation_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False)
    )
    print(f"\nWrote {out_csv}")
    print(f"Wrote {ROOT / 'gate_validation_summary.json'}")


if __name__ == "__main__":
    main()
