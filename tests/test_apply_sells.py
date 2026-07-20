"""Seam: apply_sells — reduce or remove holdings after confirmed sales."""

import pytest

from vn_screen.domain import Holding
from vn_screen.portfolio import ConfirmedSell, apply_sells, parse_sell_spec


def test_sell_reduces_shares():
    holdings = [Holding(symbol="FPT", shares=300)]
    result = apply_sells(
        holdings, [ConfirmedSell(symbol="FPT", shares=100, price=67000)]
    )
    assert result == [Holding(symbol="FPT", shares=200)]


def test_sell_all_removes_holding():
    holdings = [Holding(symbol="FPT", shares=100), Holding(symbol="MWG", shares=50)]
    result = apply_sells(
        holdings, [ConfirmedSell(symbol="FPT", shares=100, price=67000)]
    )
    assert result == [Holding(symbol="MWG", shares=50)]


def test_sell_more_than_held_raises():
    holdings = [Holding(symbol="FPT", shares=50)]
    with pytest.raises(ValueError, match="FPT"):
        apply_sells(
            holdings, [ConfirmedSell(symbol="FPT", shares=100, price=67000)]
        )


def test_parse_sell_spec():
    assert parse_sell_spec("FPT:100") == ("FPT", 100, None)
    assert parse_sell_spec("FPT:100:67000") == ("FPT", 100, 67000.0)
