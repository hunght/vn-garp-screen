"""Lightweight decision log for each screen run."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from vn_screen.portfolio import ConfirmedBuy, ConfirmedSell


def _serialize_trade(trade: ConfirmedBuy | ConfirmedSell | dict) -> dict:
    if isinstance(trade, (ConfirmedBuy, ConfirmedSell)):
        return {"symbol": trade.symbol, "shares": trade.shares, "price": trade.price}
    return trade


def append_run_log(
    path: Path,
    *,
    run_date: date,
    shortlist: list[str],
    confirmed_buys: list[ConfirmedBuy] | list[dict],
    confirmed_sells: list[ConfirmedSell] | list[dict] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    if path.exists():
        entries = json.loads(path.read_text())
    entries.append(
        {
            "date": run_date.isoformat(),
            "shortlist": shortlist,
            "confirmed_buys": [_serialize_trade(b) for b in confirmed_buys],
            "confirmed_sells": [
                _serialize_trade(s) for s in (confirmed_sells or [])
            ],
        }
    )
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")
