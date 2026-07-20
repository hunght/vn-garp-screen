"""resolve_confirms — turn CLI --confirm specs into ConfirmedBuy rows."""

import pytest

from vn_screen.cli import resolve_confirms
from vn_screen.portfolio import ConfirmedBuy


def test_resolve_uses_explicit_price():
    buys = resolve_confirms(
        ["FPT:100:67000"],
        price_lookup=lambda s: None,
    )
    assert buys == [ConfirmedBuy(symbol="FPT", shares=100, price=67000.0)]


def test_resolve_fills_price_from_lookup():
    buys = resolve_confirms(
        ["FPT:100"],
        price_lookup=lambda s: 67000 if s == "FPT" else None,
    )
    assert buys[0].price == 67000


def test_resolve_rejects_non_positive_shares():
    with pytest.raises(ValueError, match="positive"):
        resolve_confirms(["FPT:0:67000"], price_lookup=lambda s: 1)
