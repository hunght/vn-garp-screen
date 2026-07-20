from datetime import date
from pathlib import Path

from vn_screen.log import append_run_log


def test_append_run_log_adds_entry(tmp_path: Path):
    path = tmp_path / "decisions.json"
    append_run_log(
        path,
        run_date=date(2026, 7, 20),
        shortlist=["FPT", "MWG"],
        confirmed_buys=[{"symbol": "FPT", "shares": 100, "price": 67000}],
    )
    append_run_log(
        path,
        run_date=date(2026, 8, 20),
        shortlist=["FPT"],
        confirmed_buys=[],
    )
    text = path.read_text()
    assert "2026-07-20" in text
    assert "2026-08-20" in text
    assert "FPT" in text
