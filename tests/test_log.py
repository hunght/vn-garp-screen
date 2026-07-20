"""Decision log records shortlist + confirmed buys with prices."""

from datetime import date
from pathlib import Path
import json

from vn_screen.log import append_run_log
from vn_screen.portfolio import ConfirmedBuy


def test_append_run_log_records_buys_with_prices(tmp_path: Path):
    path = tmp_path / "decisions.json"
    buys = [ConfirmedBuy(symbol="FPT", shares=100, price=67000)]
    append_run_log(
        path,
        run_date=date(2026, 7, 20),
        shortlist=["FPT", "MWG"],
        confirmed_buys=buys,
    )
    data = json.loads(path.read_text())
    assert data[0]["date"] == "2026-07-20"
    assert data[0]["shortlist"] == ["FPT", "MWG"]
    assert data[0]["confirmed_buys"] == [
        {"symbol": "FPT", "shares": 100, "price": 67000}
    ]
    assert data[0]["confirmed_sells"] == []
