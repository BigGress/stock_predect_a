import pytest
import pandas as pd
from quantify_stock.screener.bullish_picks import add_bullish_picks_fields, select_latest_top_picks

def test_add_bullish_picks_fields_scoring():
    # Mock data with necessary columns
    # We need to ensure all columns accessed by the function exist or are handled safely.
    # The function checks `if "col" in cols`.
    # So we provide a minimal set to trigger specific rules.
    
    data = {
        "double_vol": [True, False, True],
        "double_breakout": [True, False, False],
        "double_ma_cross": [False, False, False],
        "shrink_3": [False, True, False],
        "trend_state": ["up", "up", "down"],
        "position_state": ["high", "low", "low"],
        "ladder_3": [False, False, True],
        "ladder_exhausted": [False, False, True],
        # Add other cols to avoid errors if they are checked without existence check (though my code checked existence)
        "low_vol_5": [False, False, False],
        "high_vol_3": [False, False, False],
        "flat_vol_3": [False, False, False]
    }
    df = pd.DataFrame(data)
    
    # Expected:
    # Row 0: double_vol(True) & double_breakout(True) => +5 (DOUBLE_VOL_CONFIRMED)
    # Row 1: shrink_3(True) & trend_state(up) => +2 (SHRINK_PULLBACK)
    # Row 2: 
    #   double_vol(True) & ~confirmed => +3 (DOUBLE_VOL_UNCONFIRMED)
    #   ladder_3(True) & exhausted(True) => -4 (LADDER_EXHAUSTED_RISK)
    #   Total: -1
    
    df = add_bullish_picks_fields(df)
    
    assert "bullish_score" in df.columns
    assert "bullish_reasons" in df.columns
    
    assert df.loc[0, "bullish_score"] == 5
    assert "DOUBLE_VOL_CONFIRMED" in df.loc[0, "bullish_reason_codes"]
    
    assert df.loc[1, "bullish_score"] == 2
    assert "SHRINK_PULLBACK" in df.loc[1, "bullish_reason_codes"]
    
    assert df.loc[2, "bullish_score"] == 3 - 4 # -1
    assert "DOUBLE_VOL_UNCONFIRMED" in df.loc[2, "bullish_reason_codes"]
    assert "LADDER_EXHAUSTED_RISK" in df.loc[2, "bullish_reason_codes"]

def test_select_latest_top_picks():
    """Test basic top N selection with date column."""
    df = pd.DataFrame({
        "symbol": ["A", "B", "C"],
        "date": pd.to_datetime(["2023-01-01", "2023-01-01", "2023-01-01"]),
        "bullish_score": [10, 5, 8]
    })
    
    top = select_latest_top_picks(df, top_n=2)
    assert len(top) == 2
    assert top.iloc[0]["symbol"] == "A"
    assert top.iloc[1]["symbol"] == "C"

def test_select_latest_top_picks_only_latest_day():
    """Test that select_latest_top_picks only returns rows from the latest trading day."""
    df = pd.DataFrame({
        "symbol": ["A", "A", "B", "B", "C"],
        "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-01", "2023-01-02", "2023-01-02"]),
        "bullish_score": [10, 5, 8, 12, 3]
    })
    
    top = select_latest_top_picks(df, top_n=2)
    
    # Should only contain 2023-01-02 rows
    assert len(top) == 2
    assert (top["date"] == pd.to_datetime("2023-01-02")).all()
    
    # Top 2 by score from latest day: B(12), A(5)
    assert top.iloc[0]["symbol"] == "B"
    assert top.iloc[0]["bullish_score"] == 12
    assert top.iloc[1]["symbol"] == "A"
    assert top.iloc[1]["bullish_score"] == 5

def test_select_latest_top_picks_empty_df():
    """Test handling of empty DataFrame."""
    df = pd.DataFrame()
    top = select_latest_top_picks(df, top_n=10)
    assert top.empty

def test_select_latest_top_picks_missing_columns():
    """Test handling of missing required columns."""
    df = pd.DataFrame({"symbol": ["A", "B"]})
    top = select_latest_top_picks(df, top_n=10)
    assert top.empty
