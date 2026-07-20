"""Investor Profile loaded once from a local config file."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class InvestorProfile:
    goal: str
    horizon_years: int
    risk_capacity: str
    risk_appetite: str
    capital_initial: float
    capital_monthly: float
    no_margin: bool
    exclude_illiquid: bool
    ethical_exclusions: tuple[str, ...] = ()


def default_profile() -> InvestorProfile:
    """SPEC §1 / ticket 0001 defaults for this owner."""
    return InvestorProfile(
        goal="long_term_wealth_growth",
        horizon_years=10,
        risk_capacity="high",
        risk_appetite="high",
        capital_initial=100_000_000,
        capital_monthly=10_000_000,
        no_margin=True,
        exclude_illiquid=True,
        ethical_exclusions=(),
    )


def load_profile(path: Path) -> InvestorProfile:
    if not path.exists():
        return default_profile()
    data = json.loads(path.read_text())
    exclusions = data.get("ethical_exclusions") or []
    return InvestorProfile(
        goal=str(data.get("goal", "long_term_wealth_growth")),
        horizon_years=int(data.get("horizon_years", 10)),
        risk_capacity=str(data.get("risk_capacity", "high")),
        risk_appetite=str(data.get("risk_appetite", "high")),
        capital_initial=float(data.get("capital_initial", 100_000_000)),
        capital_monthly=float(data.get("capital_monthly", 10_000_000)),
        no_margin=bool(data.get("no_margin", True)),
        exclude_illiquid=bool(data.get("exclude_illiquid", True)),
        ethical_exclusions=tuple(exclusions),
    )


def save_profile(path: Path, profile: InvestorProfile) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(profile)
    payload["ethical_exclusions"] = list(profile.ethical_exclusions)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
