from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import pandas as pd


def _normalize_symbol(symbol: str) -> str:
    s = str(symbol).strip()
    if "." in s:
        s = s.split(".", 1)[0]
    return s


def validate_daily_bars(df: pd.DataFrame) -> pd.DataFrame:
    required = ["date", "open", "high", "low", "close", "volume"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    out = out.sort_values("date").reset_index(drop=True)

    numeric_cols = ["open", "high", "low", "close", "volume"]
    if "turnover" in out.columns:
        numeric_cols.append("turnover")
    if "close_qfq" in out.columns:
        numeric_cols.append("close_qfq")

    for c in numeric_cols:
        out[c] = pd.to_numeric(out[c], errors="coerce")

    return out


def load_or_fetch_daily(
    symbol: str,
    cache_dir: Union[str, Path] = "./data/daily_bars",
    refresh: bool = False,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    cache_path = Path(cache_dir)
    cache_path.mkdir(parents=True, exist_ok=True)

    norm_symbol = _normalize_symbol(symbol)
    parquet_path = cache_path / f"{norm_symbol}.parquet"

    if parquet_path.exists() and not refresh:
        df = pd.read_parquet(parquet_path)
        return validate_daily_bars(df)

    import akshare as ak

    s = start_date or "19900101"
    e = end_date or pd.Timestamp.today().strftime("%Y%m%d")

    raw = ak.stock_zh_a_hist(symbol=norm_symbol, period="daily", start_date=s, end_date=e, adjust="qfq")
    if raw is None or len(raw) == 0:
        return pd.DataFrame()

    colmap = {
        "日期": "date",
        "开盘": "open",
        "最高": "high",
        "最低": "low",
        "收盘": "close",
        "成交量": "volume",
        "换手率": "turnover",
    }

    df = raw.rename(columns={k: v for k, v in colmap.items() if k in raw.columns})
    keep = [c for c in colmap.values() if c in df.columns]
    df = df[keep].copy()
    df = validate_daily_bars(df)

    df.to_parquet(parquet_path, index=False)
    return df

