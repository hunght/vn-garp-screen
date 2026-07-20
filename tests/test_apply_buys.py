"""Seam: apply_buys — merge confirmed purchases into holdings."""

from vn_screen.domain import Holding
from vn_screen.portfolio import ConfirmedBuy, apply_buys


def test_buy_adds_new_holding():
    result = apply_buys([], [ConfirmedBuy(symbol="FPT", shares=100, price=67000)])
    assert result == [Holding(symbol="FPT", shares=100)]


def test_buy_adds_shares_to_existing_holding():
    holdings = [Holding(symbol="FPT", shares=100)]
    result = apply_buys(
        holdings, [ConfirmedBuy(symbol="FPT", shares=200, price=68000)]
    )
    assert result == [Holding(symbol="FPT", shares=300)]


def test_multiple_buys_merge_and_keep_other_names():
    holdings = [Holding(symbol="MWG", shares=50)]
    result = apply_buys(
        holdings,
        [
            ConfirmedBuy(symbol="FPT", shares=100, price=67000),
            ConfirmedBuy(symbol="MWG", shares=50, price=75000),
        ],
    )
    assert result == [
        Holding(symbol="FPT", shares=100),
        Holding(symbol="MWG", shares=100),
    ]


def test_zero_share_buy_is_ignored():
    assert apply_buys([], [ConfirmedBuy(symbol="FPT", shares=0, price=1)]) == []
