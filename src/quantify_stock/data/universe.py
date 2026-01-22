from __future__ import annotations

from pathlib import Path
from typing import List, Union


def get_universe(cache_dir: Union[str, Path] = "./data/daily_bars") -> List[str]:
    cache_path = Path(cache_dir)
    if cache_path.exists():
        symbols = sorted({p.stem for p in cache_path.glob("*.parquet")})
        if symbols:
            return symbols

    try:
        import akshare as ak
    except Exception:
        return []

    try:
        spot = ak.stock_zh_a_spot_em()
    except Exception:
        return []

    for col in ("代码", "code", "symbol", "Symbol", "股票代码"):
        if col in spot.columns:
            return spot[col].astype(str).tolist()

    return []

