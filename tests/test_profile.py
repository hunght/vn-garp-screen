"""Investor Profile — one-time config (ticket 0001)."""

from pathlib import Path

from vn_screen.profile import InvestorProfile, default_profile, load_profile, save_profile


def test_default_profile_matches_spec():
    p = default_profile()
    assert p.capital_initial == 100_000_000
    assert p.capital_monthly == 10_000_000
    assert p.horizon_years == 10
    assert p.no_margin is True


def test_round_trip_profile(tmp_path: Path):
    path = tmp_path / "profile.json"
    original = default_profile()
    save_profile(path, original)
    loaded = load_profile(path)
    assert loaded == original


def test_missing_profile_returns_defaults(tmp_path: Path):
    assert load_profile(tmp_path / "missing.json") == default_profile()
