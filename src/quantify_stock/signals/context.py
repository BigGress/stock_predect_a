import pandas as pd
import numpy as np

def calculate_context(
    df: pd.DataFrame,
    ma_window: int = 20,
    position_window: int = 120,
    low_pos_threshold: float = 0.3,
    high_pos_threshold: float = 0.7,
    ladder_exhaust_lookback: int = 8,
    breakout_window: int = 20,
) -> pd.DataFrame:
    """
    Calculate trend, position, and other context features.
    
    Args:
        df: DataFrame with date, close, (close_qfq, high).
        ma_window: Window for MA trend (default 20).
        position_window: Window for position rank (default 120).
        low_pos_threshold: Threshold for low position (default 0.3).
        high_pos_threshold: Threshold for high position (default 0.7).
        ladder_exhaust_lookback: Lookback for ladder exhaustion (default 8).
        breakout_window: Window for breakout check (default 20).
        
    Returns:
        DataFrame with added columns:
        - trend_state (up/down/unknown)
        - position_state (low/high/mid)
        - ladder_exhausted
        - double_breakout
        - double_ma_cross
    """
    df = df.copy()
    
    # Use close_qfq if available, else close
    price = df["close_qfq"] if "close_qfq" in df.columns else df["close"]
    
    # Calculate High QFQ if not present but needed for breakout
    # Approximation: high_qfq = high * (price / close)
    if "high" in df.columns and "close" in df.columns:
        # Avoid division by zero
        close_safe = df["close"].replace(0, np.nan)
        factor = price / close_safe
        high_price = df["high"] * factor
        # Fill nan with price as fallback
        high_price = high_price.fillna(price)
    else:
        high_price = price

    # Trend
    ma = price.rolling(window=ma_window).mean()
    
    # Up trend: Price > MA and MA is rising
    df["trend_up"] = (price > ma) & (ma >= ma.shift(1))
    
    # Down trend: Price < MA and MA is falling
    df["trend_down"] = (price < ma) & (ma <= ma.shift(1))
    
    # State string
    df["trend_state"] = "unknown"
    df.loc[df["trend_up"], "trend_state"] = "up"
    df.loc[df["trend_down"], "trend_state"] = "down"
    
    # Position
    # Rank of current price in last N days: (price - min) / (max - min)
    roll_min = price.rolling(window=position_window).min()
    roll_max = price.rolling(window=position_window).max()
    
    # Avoid div by zero
    denom = (roll_max - roll_min).replace(0, np.nan)
    position_rank = (price - roll_min) / denom
    
    df["position_rank"] = position_rank
    
    df["position_low"] = position_rank <= low_pos_threshold
    df["position_high"] = position_rank >= high_pos_threshold
    
    df["position_state"] = "mid"
    df.loc[df["position_low"], "position_state"] = "low"
    df.loc[df["position_high"], "position_state"] = "high"
    
    # Confirmations
    
    # Ladder Exhausted: close <= max(close[t-1 ... t-lookback])
    # i.e. close did not make a new high in lookback days (excluding today?)
    # "close_qfq[t] <= max(close_qfq[t-1 ... t-lookback])"
    prev_max = price.shift(1).rolling(window=ladder_exhaust_lookback).max()
    df["ladder_exhausted"] = price <= prev_max
    
    # Double Breakout: close > max(high[t-1 ... t-N])
    prev_high_max = high_price.shift(1).rolling(window=breakout_window).max()
    df["double_breakout"] = price > prev_high_max
    
    # MA Breakout: close crosses MA from below
    # close[t] > ma[t] and close[t-1] <= ma[t-1]
    df["double_ma_cross"] = (price > ma) & (price.shift(1) <= ma.shift(1))
    
    return df
