import pandas as pd
import numpy as np

def calculate_volume_signals(
    df: pd.DataFrame,
    high_volume_multiplier: float = 1.5,
    double_volume_multiplier: float = 1.9,
    flat_volume_tolerance: float = 0.05,
    flat_volume_window: int = 3,
    low_volume_window: int = 5,
) -> pd.DataFrame:
    """
    Calculate 6 types of volume signals.
    
    Args:
        df: DataFrame with 'volume' column, sorted by date.
        high_volume_multiplier: Multiplier for High Volume rule (default 1.5).
        double_volume_multiplier: Multiplier for Double Volume rule (default 1.9).
        flat_volume_tolerance: Tolerance for Flat Volume rule (default 0.05).
        flat_volume_window: Window size for Flat Volume rule (default 3).
        low_volume_window: Window size for Low Volume rule (default 5).
        
    Returns:
        DataFrame with added boolean columns:
        - shrink_3
        - ladder_3
        - high_vol_3
        - low_vol_{low_volume_window}
        - double_vol
        - flat_vol_{flat_volume_window}
    """
    # Ensure we work on a copy to avoid SettingWithCopyWarning if passed a slice
    df = df.copy()
    
    volume = df["volume"]
    
    # 1. Shrink Volume (3 days): v[t] < v[t-1] < v[t-2]
    # Default is 3 days as per spec description "默认 3 日"
    df["shrink_3"] = (volume < volume.shift(1)) & (volume.shift(1) < volume.shift(2))
    
    # 2. Ladder Volume (3 days): v[t] > v[t-1] > v[t-2]
    df["ladder_3"] = (volume > volume.shift(1)) & (volume.shift(1) > volume.shift(2))
    
    # 3. High Volume: v[t] >= multiplier * mean(v[t-1], v[t-2], v[t-3])
    # Mean of previous 3 days (not including today)
    vol_mean_3_prev = volume.shift(1).rolling(window=3).mean()
    df["high_vol_3"] = volume >= (high_volume_multiplier * vol_mean_3_prev)
    
    # 4. Low Volume: v[t] == min(v[t-window+1 ... t])
    # Min of last window days (including today)
    vol_min_window = volume.rolling(window=low_volume_window).min()
    df[f"low_vol_{low_volume_window}"] = (volume == vol_min_window)
    
    # 5. Double Volume: v[t] >= multiplier * v[t-1]
    df["double_vol"] = volume >= (double_volume_multiplier * volume.shift(1))
    
    # 6. Flat Volume: max(volume[W]) / min(volume[W]) - 1 <= tolerance
    # Window W = {t-k+1 ... t}
    vol_max_window = volume.rolling(window=flat_volume_window).max()
    vol_min_window_flat = volume.rolling(window=flat_volume_window).min()
    
    # Avoid division by zero
    ratio = (vol_max_window / vol_min_window_flat.replace(0, np.nan)) - 1
    df[f"flat_vol_{flat_volume_window}"] = ratio <= flat_volume_tolerance
    
    return df
