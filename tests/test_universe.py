"""Seam: eligible universe — HOSE + HNX stocks only (no UPCoM, no non-stocks)."""

from vn_screen.universe import ListingRow, eligible_listings


def test_keeps_hose_and_hnx_stocks_only():
    rows = [
        ListingRow("FPT", "HOSE", "stock", "Công nghệ"),
        ListingRow("SHB", "HNX", "stock", "Ngân hàng"),
        ListingRow("ABC", "UPCOM", "stock", "Xây dựng"),
        ListingRow("E1VFVN30", "HOSE", "fund", "ETF"),
        ListingRow("ACB2401", "HOSE", "cw", "CW"),
    ]
    got = eligible_listings(rows)
    assert [r.symbol for r in got] == ["FPT", "SHB"]


def test_preserves_sector_on_eligible_rows():
    rows = [ListingRow("MWG", "HOSE", "stock", "Bán lẻ")]
    assert eligible_listings(rows)[0].sector == "Bán lẻ"
