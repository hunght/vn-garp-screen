"""CLI entry: demo screen (no network) or live vnstock pull."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from vn_screen.domain import Pick, StockMetrics, sell_watch, size_positions
from vn_screen.live import load_screen_universe, metrics_for_symbols
from vn_screen.log import append_run_log
from vn_screen.portfolio import load_portfolio
from vn_screen.screen import ShortlistEntry, build_shortlist
from vn_screen.vnstock_client import VnstockClient

DATA_DIR = Path("data")
PORTFOLIO_PATH = DATA_DIR / "portfolio.json"
LOG_PATH = DATA_DIR / "decision_log.json"
CACHE_DIR = DATA_DIR / "cache"


def demo_universe() -> list[StockMetrics]:
    """Fixed sample — enough to exercise the full pipeline offline."""
    return [
        StockMetrics(
            "FPT", "Công nghệ và thông tin", False,
            27.0, 0.48, 1e12, 1e12, 16.0, 50e9, 15.9,
        ),
        StockMetrics(
            "MWG", "Bán lẻ", False,
            23.0, 0.90, 1e12, 1e12, 19.0, 50e9, 18.5,
        ),
        StockMetrics(
            "WEAK", "Xây dựng", False,
            8.0, 0.5, 1e11, 1e11, 5.0, 50e9, 12.0,
        ),
        StockMetrics(
            "ACB", "Ngân hàng", True,
            22.0, None, 1e12, None, 14.0, 40e9, 8.0,
        ),
        StockMetrics(
            "GAS", "Tiện ích", False,
            17.0, 0.04, 1e12, 1e12, 11.0, 20e9, 15.0,
        ),
    ]


def format_shortlist(entries: list[ShortlistEntry]) -> str:
    lines = [
        f"{'Rk':>3} {'Sym':<6} {'Sector':<28} {'ROE':>6} {'Grw':>6} {'PE':>6} {'PEG':>6}"
    ]
    for e in entries:
        peg_s = f"{e.peg:.2f}" if e.peg is not None else "—"
        roe_s = f"{e.roe:.1f}" if e.roe is not None else "—"
        grw_s = f"{e.growth_rate:.1f}" if e.growth_rate is not None else "—"
        pe_s = f"{e.pe:.1f}" if e.pe is not None else "—"
        lines.append(
            f"{e.rank:>3} {e.symbol:<6} {e.sector:<28} {roe_s:>6} {grw_s:>6} {pe_s:>6} {peg_s:>6}"
        )
    return "\n".join(lines)


def run_screen(
    universe: list[StockMetrics],
    *,
    cash: float,
    picks: list[str] | None,
    price_lookup,
    title: str,
    extra_for_sell_watch: list[StockMetrics] | None = None,
) -> None:
    shortlist, gates = build_shortlist(universe)
    if extra_for_sell_watch:
        _, holding_gates = build_shortlist(extra_for_sell_watch)
        gates = {**holding_gates, **gates}

    print(f"=== {title} ({len(universe)} names screened → {len(shortlist)} shortlist) ===")
    print(format_shortlist(shortlist))

    holdings = load_portfolio(PORTFOLIO_PATH)
    flags = sell_watch(holdings, gates)
    print("\n=== Sell-watch ===")
    if not holdings:
        print("(no holdings in data/portfolio.json)")
    elif not flags:
        print("All holdings still pass gates.")
    else:
        for f in flags:
            print(f"  {f.symbol}: consider sell — {', '.join(f.failures)}")

    if picks:
        chosen = picks
    else:
        chosen = [e.symbol for e in shortlist]

    pick_objs: list[Pick] = []
    for sym in chosen:
        entry = next((e for e in shortlist if e.symbol == sym), None)
        if entry is None:
            print(f"skip {sym}: not on shortlist")
            continue
        price = price_lookup(sym)
        if price is None or price <= 0:
            print(f"skip {sym}: no price")
            continue
        pick_objs.append(Pick(symbol=sym, sector=entry.sector, price=price))

    print("\n=== Suggested sizes ===")
    if not pick_objs:
        print("(no picks)")
    else:
        for s in size_positions(pick_objs, cash=cash):
            print(f"  {s.symbol}: {s.shares} shares (~{s.value:,.0f} VND) [{s.sector}]")

    append_run_log(
        LOG_PATH,
        run_date=date.today(),
        shortlist=[e.symbol for e in shortlist],
        confirmed_buys=[],
    )
    print(f"\nLogged run → {LOG_PATH}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="VN GARP stock screen")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--demo",
        action="store_true",
        help="Run against built-in sample data (no network)",
    )
    mode.add_argument(
        "--live",
        action="store_true",
        help="Pull HOSE+HNX data via vnstock (cached under data/cache/)",
    )
    parser.add_argument("--cash", type=float, default=100_000_000, help="VND to deploy")
    parser.add_argument(
        "--pick",
        action="append",
        default=None,
        help="Symbol to size (repeatable). Default: all shortlist names.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Live only: max liquid names to fetch fundamentals for (smoke test)",
    )
    parser.add_argument(
        "--min-day-value",
        type=float,
        default=3_000_000_000,
        help="Live only: today traded-value prefilter in VND (default 3 tỷ)",
    )
    args = parser.parse_args(argv)

    if args.demo:
        prices = {"FPT": 67000, "MWG": 75000, "ACB": 23000, "GAS": 75000}
        run_screen(
            demo_universe(),
            cash=args.cash,
            picks=args.pick,
            price_lookup=lambda s: prices.get(s, 50_000),
            title="Shortlist (demo data)",
        )
        return

    client = VnstockClient(CACHE_DIR)
    print(
        f"Loading live universe (min day value ≥ {args.min_day_value/1e9:.1f} tỷ"
        + (f", limit {args.limit}" if args.limit else "")
        + ")..."
    )
    universe = load_screen_universe(
        client,
        min_day_value=args.min_day_value,
        limit=args.limit,
    )
    holdings = load_portfolio(PORTFOLIO_PATH)
    screened = {m.symbol for m in universe}
    missing = [h.symbol for h in holdings if h.symbol not in screened]
    extra = metrics_for_symbols(client, missing) if missing else []
    run_screen(
        universe,
        cash=args.cash,
        picks=args.pick,
        price_lookup=client.latest_price,
        title="Shortlist (live vnstock)",
        extra_for_sell_watch=extra,
    )


if __name__ == "__main__":
    main()
