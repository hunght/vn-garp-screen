"""Local portfolio file — current holdings the owner confirms."""

from __future__ import annotations

import json
from pathlib import Path

from vn_screen.domain import Holding


def load_portfolio(path: Path) -> list[Holding]:
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    return [Holding(symbol=row["symbol"], shares=int(row["shares"])) for row in data]


def save_portfolio(path: Path, holdings: list[Holding]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [{"symbol": h.symbol, "shares": h.shares} for h in holdings]
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
