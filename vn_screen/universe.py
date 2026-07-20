"""Eligible listing filter — pure, no network."""

from __future__ import annotations

from dataclasses import dataclass

ALLOWED_EXCHANGES = frozenset({"HOSE", "HNX"})


@dataclass(frozen=True)
class ListingRow:
    symbol: str
    exchange: str
    type: str
    sector: str


def eligible_listings(rows: list[ListingRow]) -> list[ListingRow]:
    return [
        r
        for r in rows
        if r.type == "stock" and r.exchange in ALLOWED_EXCHANGES
    ]
