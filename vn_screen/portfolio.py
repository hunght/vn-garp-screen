"""Local portfolio file — current holdings the owner confirms."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from vn_screen.domain import Holding


@dataclass(frozen=True)
class ConfirmedBuy:
    symbol: str
    shares: int
    price: float


@dataclass(frozen=True)
class ConfirmedSell:
    symbol: str
    shares: int
    price: float


def load_portfolio(path: Path) -> list[Holding]:
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    return [Holding(symbol=row["symbol"], shares=int(row["shares"])) for row in data]


def save_portfolio(path: Path, holdings: list[Holding]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [{"symbol": h.symbol, "shares": h.shares} for h in holdings]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def apply_buys(holdings: list[Holding], buys: list[ConfirmedBuy]) -> list[Holding]:
    totals: dict[str, int] = {h.symbol: h.shares for h in holdings}
    for buy in buys:
        if buy.shares <= 0:
            continue
        totals[buy.symbol] = totals.get(buy.symbol, 0) + buy.shares
    return [Holding(symbol=sym, shares=shares) for sym, shares in sorted(totals.items())]


def apply_sells(holdings: list[Holding], sells: list[ConfirmedSell]) -> list[Holding]:
    totals: dict[str, int] = {h.symbol: h.shares for h in holdings}
    for sell in sells:
        if sell.shares <= 0:
            continue
        held = totals.get(sell.symbol, 0)
        if sell.shares > held:
            raise ValueError(
                f"cannot sell {sell.shares} of {sell.symbol}: only hold {held}"
            )
        left = held - sell.shares
        if left == 0:
            totals.pop(sell.symbol, None)
        else:
            totals[sell.symbol] = left
    return [Holding(symbol=sym, shares=shares) for sym, shares in sorted(totals.items())]


def parse_confirm_spec(spec: str) -> tuple[str, int, float | None]:
    """Parse 'SYM:shares' or 'SYM:shares:price' → (symbol, shares, price|None)."""
    return _parse_trade_spec(spec)


def parse_sell_spec(spec: str) -> tuple[str, int, float | None]:
    return _parse_trade_spec(spec)


def _parse_trade_spec(spec: str) -> tuple[str, int, float | None]:
    parts = spec.split(":")
    if len(parts) not in (2, 3):
        raise ValueError(f"expected SYM:shares or SYM:shares:price, got {spec!r}")
    symbol = parts[0].strip().upper()
    if not symbol:
        raise ValueError(f"missing symbol in {spec!r}")
    try:
        shares = int(parts[1])
    except ValueError as e:
        raise ValueError(f"shares must be an integer in {spec!r}") from e
    price: float | None = None
    if len(parts) == 3:
        try:
            price = float(parts[2])
        except ValueError as e:
            raise ValueError(f"price must be a number in {spec!r}") from e
    return symbol, shares, price
