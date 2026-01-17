import pandas as pd
import numpy as np
from typing import Dict, Optional

DEFAULT_SCORING_CONFIG = {
    # Positive
    "double_vol_confirmed": 5,
    "double_vol_unconfirmed": 3,
    "shrink_uptrend": 2,
    "shrink_downtrend_lowpos": 2,
    "low_vol_lowpos": 2,
    "high_vol_lowpos": 2,
    # Negative / Risk
    "ladder_exhausted": -4,
    "ladder_only": -1,
    "flat_downtrend": 1, # Positive in design
    "flat_uptrend": -2,
    "high_vol_highpos": -3
}

def add_bullish_picks_fields(df: pd.DataFrame, config: Optional[Dict[str, int]] = None) -> pd.DataFrame:
    """
    Add bullish_score, bullish_reason_codes, and bullish_reasons columns to the DataFrame.
    """
    if df.empty:
        return df
    
    cfg = config or DEFAULT_SCORING_CONFIG
    
    # Initialize score
    df["bullish_score"] = 0
    df["bullish_reason_codes"] = pd.Series("", index=df.index, dtype=object)
    df["bullish_reasons"] = pd.Series("", index=df.index, dtype=object)
    
    # Helper to add score and reason
    def apply_rule(condition, points, code, reason_text):
        mask = condition
        if not mask.any():
            return
            
        # Update score
        df.loc[mask, "bullish_score"] += points
        
        # Update codes
        # If not empty, add separator
        current_codes = df.loc[mask, "bullish_reason_codes"]
        sep_codes = np.where(current_codes == "", "", ";")
        # Ensure we are working with compatible types for addition
        df.loc[mask, "bullish_reason_codes"] = current_codes + sep_codes + code
        
        # Update reasons
        current_reasons = df.loc[mask, "bullish_reasons"]
        sep_reasons = np.where(current_reasons == "", "", " | ")
        df.loc[mask, "bullish_reasons"] = current_reasons + sep_reasons + reason_text

    # Pre-check columns exist
    cols = df.columns
    
    # --- Positive Rules ---
    
    # Double Vol
    if "double_vol" in cols:
        confirmed = pd.Series(False, index=df.index)
        if "double_breakout" in cols and "double_ma_cross" in cols:
            confirmed = (df["double_breakout"] | df["double_ma_cross"])
        
        # Confirmed
        apply_rule(
            (df["double_vol"] == True) & confirmed,
            cfg["double_vol_confirmed"],
            "DOUBLE_VOL_CONFIRMED",
            "倍量柱且突破/站上均线"
        )
        
        # Unconfirmed
        apply_rule(
            (df["double_vol"] == True) & (~confirmed),
            cfg["double_vol_unconfirmed"],
            "DOUBLE_VOL_UNCONFIRMED",
            "倍量柱但未确认突破"
        )

    # Shrink Vol
    if "shrink_3" in cols:
        is_uptrend = (df["trend_state"] == "up") if "trend_state" in cols else pd.Series(False, index=df.index)
        is_downtrend = (df["trend_state"] == "down") if "trend_state" in cols else pd.Series(False, index=df.index)
        is_lowpos = (df["position_state"] == "low") if "position_state" in cols else pd.Series(False, index=df.index)

        apply_rule(
            (df["shrink_3"] == True) & is_uptrend,
            cfg["shrink_uptrend"],
            "SHRINK_PULLBACK",
            "上涨趋势缩量回调"
        )
        
        apply_rule(
            (df["shrink_3"] == True) & is_downtrend & is_lowpos,
            cfg["shrink_downtrend_lowpos"],
            "SHRINK_BOTTOMING",
            "低位缩量企稳"
        )

    # Low Vol (Assume low_vol_5)
    if "low_vol_5" in cols and "position_state" in cols:
        apply_rule(
            (df["low_vol_5"] == True) & (df["position_state"] == "low"),
            cfg["low_vol_lowpos"],
            "LOW_VOL_BOTTOMING",
            "低位百日低量"
        )
        
    # High Vol (Accumulation?)
    if "high_vol_3" in cols and "position_state" in cols:
        apply_rule(
            (df["high_vol_3"] == True) & (df["position_state"] == "low"),
            cfg["high_vol_lowpos"],
            "HIGH_VOL_ACCUMULATION",
            "低位高量吸筹"
        )

    # --- Negative / Risk Rules ---
    
    # Ladder Vol
    if "ladder_3" in cols:
        exhausted = (df["ladder_exhausted"] == True) if "ladder_exhausted" in cols else pd.Series(False, index=df.index)
        
        apply_rule(
            (df["ladder_3"] == True) & exhausted,
            cfg["ladder_exhausted"],
            "LADDER_EXHAUSTED_RISK",
            "梯量柱乏力(滞涨)"
        )
        
        apply_rule(
            (df["ladder_3"] == True) & (~exhausted),
            cfg["ladder_only"],
            "LADDER_VOL_RISK",
            "梯量柱(需警惕透支)"
        )

    # Flat Vol
    if "flat_vol_3" in cols and "trend_state" in cols:
        apply_rule(
            (df["flat_vol_3"] == True) & (df["trend_state"] == "up"),
            cfg["flat_uptrend"],
            "FLAT_UPTREND_RISK",
            "上涨末端平量(多空平衡)"
        )
        apply_rule(
            (df["flat_vol_3"] == True) & (df["trend_state"] == "down"),
            cfg["flat_downtrend"],
            "FLAT_DOWNTREND_REBOUND",
            "下跌末端平量(反弹预期)"
        )

    # High Vol Risk
    if "high_vol_3" in cols and "position_state" in cols:
        apply_rule(
            (df["high_vol_3"] == True) & (df["position_state"] == "high"),
            cfg["high_vol_highpos"],
            "HIGH_VOL_DISTRIBUTION_RISK",
            "高位高量(出货风险)"
        )
    
    return df

def select_latest_top_picks(df: pd.DataFrame, top_n: int = 50) -> pd.DataFrame:
    """
    Select top N picks based on bullish_score from the LATEST trading day only.
    """
    if df.empty or "bullish_score" not in df.columns or "date" not in df.columns:
        return pd.DataFrame()
    
    # Filter to latest trading day
    latest_date = df["date"].max()
    latest_df = df[df["date"] == latest_date].copy()
    
    # Sort by score descending, take top N
    return latest_df.sort_values("bullish_score", ascending=False).head(top_n)
