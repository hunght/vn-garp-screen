"""holdings_as_existing — value current book for sector-cap sizing."""

from vn_screen.cli import holdings_as_existing
from vn_screen.domain import ExistingPosition, Holding


def test_values_holdings_with_sector_and_price():
    got = holdings_as_existing(
        [Holding(symbol="FPT", shares=100)],
        sector_by_symbol={"FPT": "Công nghệ"},
        price_lookup=lambda s: 67000,
    )
    assert got == [
        ExistingPosition(symbol="FPT", sector="Công nghệ", value=6_700_000)
    ]


def test_skips_holding_without_price_or_sector():
    assert (
        holdings_as_existing(
            [Holding(symbol="X", shares=10)],
            sector_by_symbol={},
            price_lookup=lambda s: None,
        )
        == []
    )
