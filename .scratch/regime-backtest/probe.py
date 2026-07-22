"""Probe: which index/ETF symbols vnstock can fetch, and column shape."""

import time

from vnstock import Quote

CANDIDATES = ["VNINDEX", "VN30", "E1VFVN30", "FUEVN100"]
START = "2010-01-01"
END = "2026-07-21"


def try_symbol(sym: str):
    for source in ("VCI", "TCBS", "MSN"):
        try:
            q = Quote(symbol=sym, source=source)
            df = q.history(start=START, end=END, interval="1D")
            if df is None or len(df) == 0:
                print(f"[{sym}/{source}] empty")
                continue
            cols = list(df.columns)
            first = df.iloc[0]
            last = df.iloc[-1]
            tcol = "time" if "time" in cols else cols[0]
            print(
                f"[{sym}/{source}] rows={len(df)} cols={cols} "
                f"first={first[tcol]} last={last[tcol]}"
            )
            return
        except Exception as e:
            print(f"[{sym}/{source}] ERROR {type(e).__name__}: {str(e)[:120]}")
        time.sleep(3)


for s in CANDIDATES:
    try_symbol(s)
    time.sleep(3)
