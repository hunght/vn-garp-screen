"""Lightweight decision log for each screen run."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from vn_screen.portfolio import ConfirmedBuy


def append_run_log(
    path: Path,
    *,
    run_date: date,
    shortlist: list[str],
    confirmed_buys: list[ConfirmedBuy] | list[dict],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    if path.exists():
        entries = json.loads(path.read_text())
    serialized = []
    for buy in confirmed_buys:
        if isinstance(buy, ConfirmedBuy):
            serialized.append(
                {"symbol": buy.symbol, "shares": buy.shares, "price": buy.price}
            )
        else:
            serialized.append(buy)
    entries.append(
        {
            "date": run_date.isoformat(),
            "shortlist": shortlist,
            "confirmed_buys": serialized,
        }
    )
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")
