import sys
from unittest.mock import MagicMock

# Mock akshare before importing anything that uses it
sys.modules["akshare"] = MagicMock()

import pandas as pd
import pytest
from pathlib import Path
from quantify_stock.screener.run import run_screener
from quantify_stock.data.daily_bars import validate_daily_bars

def test_screener_turnover_filter(tmp_path):
    # Setup cache
    cache_dir = tmp_path / "data"
    cache_dir.mkdir()
    
    symbol = "000001"
    
    # Create fake data
    dates = pd.date_range("20230101", periods=5)
    # turnovers: 1.0, 5.0, 10.0, 15.0, 20.0
    turnovers = [1.0, 5.0, 10.0, 15.0, 20.0]
    
    df = pd.DataFrame({
        "date": dates,
        "open": 10.0,
        "high": 11.0,
        "low": 9.0,
        "close": 10.5,
        "volume": 1000.0,
        "turnover": turnovers,
    })
    
    validate_daily_bars(df)
    
    df.to_parquet(cache_dir / f"{symbol}.parquet")
    
    # Case 1: Filter 5% <= turnover <= 15%
    # Expected: 5.0, 10.0, 15.0 (3 rows)
    res = run_screener(
        symbols=[symbol],
        cache_dir=str(cache_dir),
        filter_params={"min_turnover": 5.0, "max_turnover": 15.0}
    )
    
    assert not res.empty
    assert len(res) == 3
    assert res["turnover"].min() >= 5.0
    assert res["turnover"].max() <= 15.0
    
    # Case 2: Filter turnover >= 15%
    # Expected: 15.0, 20.0 (2 rows)
    res = run_screener(
        symbols=[symbol],
        cache_dir=str(cache_dir),
        filter_params={"min_turnover": 15.0}
    )
    assert len(res) == 2
    assert res["turnover"].min() >= 15.0

    # Case 3: Turnover missing (NaN) handling
    # Add a row with NaN turnover
    df_nan = df.copy()
    df_nan.loc[0, "turnover"] = float("nan") # first row was 1.0
    df_nan.to_parquet(cache_dir / f"{symbol}_nan.parquet")
    
    # Filter 5-15. Original row 0 (1.0) is now NaN. Row 1 (5.0), 2 (10.0), 3 (15.0) should match.
    # Row 4 (20.0) excluded.
    # NaN should be excluded.
    res = run_screener(
        symbols=[f"{symbol}_nan"],
        cache_dir=str(cache_dir),
        filter_params={"min_turnover": 5.0, "max_turnover": 15.0}
    )
    assert len(res) == 3
    assert not res["turnover"].isna().any()
