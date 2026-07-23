"""vnstock-backed MarketClient with on-disk cache and polite rate limiting."""

from __future__ import annotations

import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from vn_screen.adapt import RawFundamentals
from vn_screen.metrics import average_daily_value, daily_values_from_ohlcv
from vn_screen.universe import ListingRow

# Quote history caching handled via pickle keys; price scale lives in metrics.


class VnstockClient:
    def __init__(
        self,
        cache_dir: Path,
        *,
        sleep_s: float = 5.0,
        adtv_days: int = 40,
        rate_limit_wait_s: float = 25.0,
    ):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.sleep_s = sleep_s
        self.adtv_days = adtv_days
        self.rate_limit_wait_s = rate_limit_wait_s
        self._price_board: pd.DataFrame | None = None
        self._listings: list[ListingRow] | None = None

    def list_symbols(self) -> list[ListingRow]:
        if self._listings is not None:
            return list(self._listings)
        from vnstock import Listing

        listing = Listing()
        ex = self._call(listing.symbols_by_exchange)
        ind = self._call(listing.symbols_by_industries)
        merged = ex.merge(ind[["symbol", "industry_name"]], on="symbol", how="left")
        rows: list[ListingRow] = []
        for r in merged.itertuples(index=False):
            rows.append(
                ListingRow(
                    symbol=str(r.symbol),
                    exchange=str(r.exchange) if pd.notna(r.exchange) else "",
                    type=str(r.type) if pd.notna(r.type) else "",
                    sector=str(r.industry_name) if pd.notna(r.industry_name) else "",
                )
            )
        self._listings = rows
        return list(rows)

    def day_traded_values(self, symbols: list[str]) -> dict[str, float]:
        pb = self._ensure_price_board(symbols)
        out: dict[str, float] = {}
        for r in pb.itertuples(index=False):
            if r.symbol in symbols:
                val = float(r.total_value) if pd.notna(r.total_value) else 0.0
                out[str(r.symbol)] = val
        return out

    def latest_price(self, symbol: str) -> float | None:
        pb = self._ensure_price_board([symbol])
        hit = pb[pb["symbol"] == symbol]
        if hit.empty:
            return None
        price = hit.iloc[0]["close_price"]
        if pd.isna(price) or float(price) <= 0:
            return None
        return float(price)

    def fetch_fundamentals(self, symbol: str, sector: str) -> RawFundamentals | None:
        try:
            ratio = self._cached_frame(f"ratio_{symbol}", lambda: self._fetch_ratio(symbol))
            income = self._cached_frame(
                f"income_{symbol}", lambda: self._fetch_income(symbol)
            )
            cashflow = self._cached_frame(
                f"cashflow_{symbol}", lambda: self._fetch_cashflow(symbol)
            )
            history = self._cached_frame(
                f"history_{symbol}", lambda: self._fetch_history(symbol)
            )
        except Exception:
            return None

        if ratio is None or ratio.empty:
            return None

        latest = ratio.iloc[-1]
        roe = _num(latest.get("roe_trailling"))
        if roe is None:
            roe = _num(latest.get("roe"))
        de_pct = _num(latest.get("debt_to_equity"))
        pe = _num(latest.get("pe_ratio"))

        net_profit = None
        net_profit_history: tuple[float, ...] = ()
        eps_history: tuple[float, ...] = ()
        revenue_history: tuple[float, ...] = ()
        rev_start = rev_end = eps_start = eps_end = None
        rev_years = eps_years = 0.0
        if income is not None and not income.empty:
            inc = income.copy()
            inc = inc.loc[:, ~inc.columns.duplicated()]
            inc["period"] = inc["period"].astype(str)
            inc = inc.sort_values("period")
            last = inc.iloc[-1]
            net_profit = _num(last.get("net_profit"))
            profit_col = "net_profit"
            if net_profit is None:
                profit_col = "profit_after_tax_for_shareholders_of_parent_company"
                net_profit = _num(last.get(profit_col))
            net_profit_history = _yearly_series(inc, profit_col)
            eps_history = _yearly_series(inc, "earnings_per_share_vnd")
            revenue_history = _yearly_series(inc, "revenue")
            if len(inc) >= 2:
                first = inc.iloc[0]
                years = float(len(inc) - 1)
                if "revenue" in inc.columns:
                    rev_start = _num(first["revenue"])
                    rev_end = _num(last["revenue"])
                    rev_years = years
                eps_start = _num(first.get("earnings_per_share_vnd"))
                eps_end = _num(last.get("earnings_per_share_vnd"))
                eps_years = years

        ocf = None
        ocf_history: tuple[float, ...] = ()
        if cashflow is not None and not cashflow.empty:
            cf = cashflow.copy()
            cf = cf.loc[:, ~cf.columns.duplicated()]
            if "period" in cf.columns:
                cf["period"] = cf["period"].astype(str)
                cf = cf.sort_values("period")
            ocf = _num(cf.iloc[-1].get("operating_cash_flow"))
            ocf_history = _yearly_series(cf, "operating_cash_flow")

        adtv = self._adtv_from_history(history)

        return RawFundamentals(
            symbol=symbol,
            sector=sector,
            roe=roe,
            debt_to_equity_pct=de_pct,
            net_profit=net_profit,
            operating_cash_flow=ocf,
            revenue_start=rev_start,
            revenue_end=rev_end,
            revenue_years=rev_years,
            eps_start=eps_start,
            eps_end=eps_end,
            eps_years=eps_years,
            pe=pe,
            adtv=adtv,
            ocf_history=ocf_history,
            net_profit_history=net_profit_history,
            eps_history=eps_history,
            revenue_history=revenue_history,
        )

    def _adtv_from_history(self, history: pd.DataFrame | None) -> float | None:
        if history is None or history.empty:
            return None
        rows = history[["close", "volume"]].to_dict(orient="records")
        values = daily_values_from_ohlcv(rows)
        if len(values) > self.adtv_days:
            values = values[-self.adtv_days :]
        return average_daily_value(values)

    def _ensure_price_board(self, symbols: list[str]) -> pd.DataFrame:
        if self._price_board is not None:
            return self._price_board
        path = self.cache_dir / "price_board.pkl"
        if path.exists() and _fresh(path, hours=12):
            self._price_board = pd.read_pickle(path)
            return self._price_board
        from vnstock import Trading

        pb = self._call(lambda: Trading().price_board(symbols))
        pb.to_pickle(path)
        self._price_board = pb
        return pb

    def _fetch_ratio(self, symbol: str) -> pd.DataFrame:
        from vnstock import Fundamental

        return Fundamental().equity(symbol).ratio(orient="time_series")

    def _fetch_income(self, symbol: str) -> pd.DataFrame:
        from vnstock import Fundamental

        df = (
            Fundamental()
            .equity(symbol)
            .income_statement(period="year", orient="time_series")
        )
        return df.loc[:, ~df.columns.duplicated()]

    def _fetch_cashflow(self, symbol: str) -> pd.DataFrame:
        from vnstock import Fundamental

        return (
            Fundamental()
            .equity(symbol)
            .cash_flow(period="year", orient="time_series")
        )

    def _fetch_history(self, symbol: str) -> pd.DataFrame:
        from vnstock import Quote

        end = date.today()
        start = end - timedelta(days=int(self.adtv_days * 1.8))
        return Quote(symbol=symbol).history(
            start=start.isoformat(), end=end.isoformat()
        )

    def _cached_frame(self, key: str, fetch):
        path = self.cache_dir / f"{key}.pkl"
        if path.exists():
            return pd.read_pickle(path)
        df = self._call(fetch)
        if df is None:
            pd.DataFrame().to_pickle(path)
            return pd.DataFrame()
        if isinstance(df, pd.DataFrame):
            df = df.copy()
            if not df.empty:
                df = df.loc[:, ~df.columns.duplicated()]
            df.to_pickle(path)
            return df
        return pd.DataFrame()

    def _call(self, fn, retries: int = 6):
        last = None
        for attempt in range(retries):
            time.sleep(self.sleep_s)
            try:
                return fn()
            except SystemExit as e:
                last = e
                time.sleep(self.rate_limit_wait_s * (attempt + 1))
            except Exception as e:
                msg = str(e).lower()
                if "rate limit" in msg or "giới hạn" in msg:
                    last = e
                    time.sleep(self.rate_limit_wait_s * (attempt + 1))
                else:
                    raise
        raise RuntimeError(f"vnstock call failed after retries: {last}")


def _yearly_series(frame: pd.DataFrame, column: str) -> tuple[float, ...]:
    """Extract a numeric yearly column (oldest → newest), skipping blank years."""
    if column not in frame.columns:
        return ()
    values = [_num(v) for v in frame[column].tolist()]
    return tuple(v for v in values if v is not None)


def _num(v) -> float | None:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _fresh(path: Path, hours: float) -> bool:
    age_h = (time.time() - path.stat().st_mtime) / 3600
    return age_h < hours
