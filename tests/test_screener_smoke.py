import sys
from unittest.mock import MagicMock

# Mock akshare before importing anything that uses it
sys.modules["akshare"] = MagicMock()

import pandas as pd
import pytest
from pathlib import Path
from quantify_stock.screener.run import run_screener
from quantify_stock.data.daily_bars import validate_daily_bars

def test_screener_smoke(tmp_path):
    # Setup cache
    cache_dir = tmp_path / "data"
    cache_dir.mkdir()
    
    symbol = "000001"
    
    # Create fake data
    dates = pd.date_range("20230101", periods=100)
    df = pd.DataFrame({
        "date": dates,
        "open": 10.0,
        "high": 11.0,
        "low": 9.0,
        "close": 10.5,
        "volume": 1000.0,
        "turnover": 5.0,
    })
    # Make some volume signals
    df.loc[98, "volume"] = 2000.0 # Double volume
    
    validate_daily_bars(df)
    
    df.to_parquet(cache_dir / f"{symbol}.parquet")
    
    # Run screener
    # We mock fetch/load by providing cache_dir where file exists.
    # run_screener calls load_or_fetch_daily.
    # load_or_fetch_daily checks cache first.
    
    res = run_screener(
        symbols=[symbol],
        start_date="20230101",
        end_date="20231231",
        output_path=str(tmp_path / "output.csv"),
        cache_dir=str(cache_dir)
    )
    
    assert not res.empty
    assert "double_vol" in res.columns
    
    # Assert bullish scoring fields are present
    assert "bullish_score" in res.columns
    assert "bullish_reasons" in res.columns
    assert "bullish_reason_codes" in res.columns
    
    assert len(res) == 100
    
    # Check output file
    assert (tmp_path / "output.csv").exists()
