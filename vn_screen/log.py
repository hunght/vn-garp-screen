"""Lightweight decision log for each screen run."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path


def append_run_log(
    path: Path,
    *,
    run_date: date,
    shortlist: list[str],
    confirmed_buys: list[dict],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    if path.exists():
        entries = json.loads(path.read_text())
    entries.append(
        {
            "date": run_date.isoformat(),
            "shortlist": shortlist,
            "confirmed_buys": confirmed_buys,
        }
    )
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")
