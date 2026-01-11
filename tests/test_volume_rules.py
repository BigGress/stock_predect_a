import pandas as pd
import pytest
from quantify_stock.signals.volume_rules import calculate_volume_signals

def test_shrink_volume():
    # v[t] < v[t-1] < v[t-2]
    # Dates: 0, 1, 2, 3
    # Vols:  100, 90, 80, 70
    # 2: 80 < 90 < 100 -> True
    # 3: 70 < 80 < 90 -> True
    
    df = pd.DataFrame({
        "volume": [100, 90, 80, 70, 75]
    })
    res = calculate_volume_signals(df)
    
    assert not res["shrink_3"][0] # NaNs/False
    assert not res["shrink_3"][1]
    assert res["shrink_3"][2] == True
    assert res["shrink_3"][3] == True
    assert res["shrink_3"][4] == False # 75 > 70

def test_ladder_volume():
    # v[t] > v[t-1] > v[t-2]
    df = pd.DataFrame({
        "volume": [10, 20, 30, 40, 35]
    })
    res = calculate_volume_signals(df)
    
    assert res["ladder_3"][2] == True
    assert res["ladder_3"][3] == True
    assert res["ladder_3"][4] == False

def test_high_volume():
    # v[t] >= 1.5 * mean(prev 3)
    # 10, 10, 10. Mean 10. Next needs >= 15.
    df = pd.DataFrame({
        "volume": [10, 10, 10, 15, 10]
    })
    res = calculate_volume_signals(df, high_volume_multiplier=1.5)
    assert res["high_vol_3"][3] == True
    assert res["high_vol_3"][4] == False

def test_low_volume():
    # min in window 5
    v = [100, 90, 80, 70, 60, 60, 61]
    # 0..4 (5 items): min is 60 at index 4.
    df = pd.DataFrame({"volume": v})
    res = calculate_volume_signals(df, low_volume_window=5)
    
    assert res["low_vol_5"][4] == True
    assert res["low_vol_5"][5] == True # window 1..5: 90,80,70,60,60. min is 60.
    assert res["low_vol_5"][6] == False # window 2..6: 80..61. min is 60. 61 != 60.

def test_double_volume():
    # v[t] >= 1.9 * v[t-1]
    df = pd.DataFrame({
        "volume": [100, 190, 200]
    })
    res = calculate_volume_signals(df, double_volume_multiplier=1.9)
    
    assert res["double_vol"][1] == True  # 190 >= 1.9*100
    assert res["double_vol"][2] == False # 200 < 1.9*190

def test_flat_volume():
    # max/min - 1 <= tolerance
    # 100, 102, 98. min=98, max=102. 102/98 - 1 = 0.0408 <= 0.05
    df = pd.DataFrame({
        "volume": [100, 102, 98, 110]
    })
    res = calculate_volume_signals(df, flat_volume_tolerance=0.05, flat_volume_window=3)
    
    # Index 2: window 0..2 [100, 102, 98]. Match.
    assert res["flat_vol_3"][2] == True
    
    # Index 3: window 1..3 [102, 98, 110]. min=98, max=110. 110/98-1 = 0.12 > 0.05. False.
    assert res["flat_vol_3"][3] == False
