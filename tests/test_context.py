import pandas as pd
import numpy as np
import pytest
from quantify_stock.signals.context import calculate_context

def test_trend():
    # Up Trend: price > MA20 and MA20 rising
    # Construct a series where price is strictly increasing, so MA will be rising and price > MA
    prices = np.linspace(10, 20, 30) # 30 days
    df = pd.DataFrame({"close": prices})
    
    res = calculate_context(df, ma_window=5) # use smaller window
    
    # After window 5, MA should be defined.
    # Price is increasing, so MA is increasing. Price > MA.
    assert res["trend_up"][10] == True
    assert res["trend_state"][10] == "up"
    
    # Down Trend
    prices_down = np.linspace(20, 10, 30)
    df_down = pd.DataFrame({"close": prices_down})
    res_down = calculate_context(df_down, ma_window=5)
    
    assert res_down["trend_down"][10] == True
    assert res_down["trend_state"][10] == "down"

def test_position():
    # Rank in window
    # 0, 10, ..., 100
    prices = np.linspace(0, 100, 11) # 0, 10, 20... 100
    df = pd.DataFrame({"close": prices})
    
    # window=11. At index 10 (value 100), min=0, max=100. rank=1.0. High.
    res = calculate_context(df, position_window=11, high_pos_threshold=0.8)
    
    assert res["position_rank"][10] == 1.0
    assert res["position_high"][10] == True
    assert res["position_state"][10] == "high"
    
    # At index 0 (value 0), min=0, max=0 (window 11, but start).
    # Pandas rolling min/max at start will include only available.
    # index 0: min=0, max=0. rank=NaN (div by 0).
    
    # Check low
    assert np.isnan(res["position_rank"][0])
    
    # Let's make price drop to test low.
    prices2 = [100]*10 + [10]
    df2 = pd.DataFrame({"close": prices2})
    res2 = calculate_context(df2, position_window=10, low_pos_threshold=0.2)
    
    # index 10 (value 10). window [100, ..., 10]. min=10, max=100.
    # rank = (10 - 10) / (100 - 10) = 0.
    assert res2["position_low"][10] == True

def test_breakout():
    # Double Breakout: close > max(high[t-1 ... t-N])
    # 10, 10, 10, 11
    df = pd.DataFrame({
        "close": [10, 10, 10, 11],
        "high": [10, 10, 10, 11]
    })
    res = calculate_context(df, breakout_window=3)
    
    # Index 3: prev 3 highs [10, 10, 10]. max=10.
    # close=11 > 10. True.
    assert res["double_breakout"][3] == True
    
    # Index 2: prev 3 (partial) [10, 10]. max=10. close=10. False.
    assert res["double_breakout"][2] == False
