"""Seam: parse_confirm_spec — CLI confirm string → symbol, shares, optional price."""

import pytest

from vn_screen.portfolio import parse_confirm_spec


def test_parse_symbol_and_shares():
    assert parse_confirm_spec("FPT:400") == ("FPT", 400, None)


def test_parse_symbol_shares_and_price():
    assert parse_confirm_spec("FPT:400:67000") == ("FPT", 400, 67000.0)


def test_parse_rejects_bad_shape():
    with pytest.raises(ValueError):
        parse_confirm_spec("FPT")
    with pytest.raises(ValueError):
        parse_confirm_spec("FPT:abc")
