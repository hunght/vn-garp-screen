"""Seam 3: size_positions — equal-weight, whole lots, sector cap."""

from vn_screen.domain import Pick, PositionSize, size_positions


def test_two_picks_split_cash_equally_in_whole_lots():
    # 100M cash, 2 names at 50_000 → target 50M each → exactly 10 lots (1000 shares)
    # sector_cap=1.0 isolates equal-weight/lot behaviour from the concentration rule
    picks = [
        Pick(symbol="A", sector="Tech", price=50_000),
        Pick(symbol="B", sector="Retail", price=50_000),
    ]
    sizes = size_positions(picks, cash=100_000_000, sector_cap=1.0)
    assert sizes == [
        PositionSize(symbol="A", sector="Tech", shares=1000, value=50_000_000),
        PositionSize(symbol="B", sector="Retail", shares=1000, value=50_000_000),
    ]


def test_rounds_down_to_whole_lots():
    # target 50M at 55_000 → lot value 5.5M → 9 lots = 900 shares = 49.5M
    picks = [
        Pick(symbol="A", sector="Tech", price=55_000),
        Pick(symbol="B", sector="Retail", price=55_000),
    ]
    sizes = size_positions(picks, cash=100_000_000, sector_cap=1.0)
    assert sizes[0].shares == 900
    assert sizes[0].value == 49_500_000


def test_single_name_equal_weight_is_capped_by_sector_limit():
    # With only 2 picks, equal weight is 50% — sector cap 30% trims each sector.
    picks = [
        Pick(symbol="A", sector="Tech", price=50_000),
        Pick(symbol="B", sector="Retail", price=50_000),
    ]
    sizes = size_positions(picks, cash=100_000_000, sector_cap=0.30)
    assert sizes[0].value == 30_000_000
    assert sizes[1].value == 30_000_000


def test_sector_cap_limits_concentration():
    # 100M cash, 30% cap → max 30M in one sector.
    # Three same-sector names at 50_000: equal target ~33.3M would breach cap.
    picks = [
        Pick(symbol="A", sector="Bank", price=50_000),
        Pick(symbol="B", sector="Bank", price=50_000),
        Pick(symbol="C", sector="Bank", price=50_000),
    ]
    sizes = size_positions(picks, cash=100_000_000, sector_cap=0.30)
    total_bank = sum(s.value for s in sizes)
    assert total_bank <= 30_000_000
    assert all(s.shares % 100 == 0 for s in sizes)


def test_skips_name_when_even_one_lot_breaches_sector_cap():
    # After spending 30M on first bank name, second bank cannot fit a 10M lot.
    picks = [
        Pick(symbol="A", sector="Bank", price=100_000),  # 1 lot = 10M
        Pick(symbol="B", sector="Bank", price=100_000),
    ]
    # With 2 picks, equal target = 50M each, but sector cap 30M total.
    # First gets min(50M, 30M) = 30M → 3 lots = 30M. Second has sector room 0.
    sizes = size_positions(picks, cash=100_000_000, sector_cap=0.30)
    by_sym = {s.symbol: s for s in sizes}
    assert by_sym["A"].value == 30_000_000
    assert by_sym["B"].shares == 0
    assert by_sym["B"].value == 0


def test_empty_picks_returns_empty():
    assert size_positions([], cash=100_000_000) == []


def test_sector_cap_counts_existing_holdings():
    # Portfolio after deploy = 20M existing Tech + 100M cash = 120M.
    # 30% cap → 36M Tech max. Already 20M → only 16M room for new Tech buy.
    from vn_screen.domain import ExistingPosition

    picks = [Pick(symbol="A", sector="Tech", price=50_000)]
    existing = [ExistingPosition(symbol="OLD", sector="Tech", value=20_000_000)]
    sizes = size_positions(
        picks, cash=100_000_000, sector_cap=0.30, existing=existing
    )
    assert sizes[0].value == 15_000_000
    assert sizes[0].shares == 300  # 3 lots × 100; 16M room rounds down


def test_existing_at_sector_cap_blocks_same_sector_buy():
    from vn_screen.domain import ExistingPosition

    # Portfolio = 40M + 10M cash = 50M; 30% = 15M. Bank already 40M > 15M → 0 room.
    picks = [Pick(symbol="B", sector="Bank", price=50_000)]
    existing = [ExistingPosition(symbol="ACB", sector="Bank", value=40_000_000)]
    sizes = size_positions(picks, cash=10_000_000, sector_cap=0.30, existing=existing)
    assert sizes[0].shares == 0
