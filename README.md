# VN Stock Screen

Single-user GARP decision-support tool for Vietnamese stocks (HOSE + HNX).
Advisory only — recommends; does not place trades.

See [SPEC.md](SPEC.md) for product decisions.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
# or: pip install pytest pandas vnstock
```

## Run tests

```bash
pytest
```

## Demo (no network)

```bash
python -m vn_screen.cli --demo
python -m vn_screen.cli --demo --pick FPT --pick MWG --cash 100000000
```

## Live (vnstock)

First run is slow under the guest rate limit (~20 req/min); results cache under
`data/cache/`.

```bash
# smoke: a few liquid names
python -m vn_screen.cli --live --limit 5

# full liquid field (today ≥ 3 tỷ VND prefilter, then real ~40-day ADTV in gates)
python -m vn_screen.cli --live
```

Holdings: `data/portfolio.json`. Each run appends to `data/decision_log.json`.

## Seams (domain API)

| Seam | Function |
|---|---|
| Gates | `evaluate_gates` |
| Rank | `rank_by_peg` / `peg` |
| Size | `size_positions` |
| Sell-watch | `sell_watch` |
| Screen | `build_shortlist` |
