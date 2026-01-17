import pandas as pd
from typing import List, Optional
from pathlib import Path
import datetime

from ..data.universe import get_universe
from ..data.daily_bars import load_or_fetch_daily
from ..signals.volume_rules import calculate_volume_signals
from ..signals.context import calculate_context
from .bullish_picks import add_bullish_picks_fields, select_latest_top_picks

def run_screener(
    symbols: Optional[List[str]] = None,
    start_date: str = None,
    end_date: str = None,
    output_path: Optional[str] = None,
    cache_dir: str = "./data/daily_bars",
    signal_params: Optional[dict] = None,
    context_params: Optional[dict] = None,
    filter_params: Optional[dict] = None,
    scoring_params: Optional[dict] = None,
) -> pd.DataFrame:
    """
    Run screener for a list of symbols over a date range.
    
    Args:
        symbols: List of symbols. If None, uses all A-shares.
        start_date: Start date for OUTPUT (YYYYMMDD). Data is fetched from beginning to ensure correct signals.
        end_date: End date for OUTPUT (YYYYMMDD).
        output_path: Path to save results (csv or parquet).
        cache_dir: Directory for data cache.
        signal_params: Optional dict of parameters passed to calculate_volume_signals.
        context_params: Optional dict of parameters passed to calculate_context.
        filter_params: Optional dict for filtering results (e.g. min_turnover, pick_top_n, min_bullish_score).
        scoring_params: Optional dict of weights for bullish scoring.
    """
    if symbols is None:
        print("Fetching universe...")
        symbols = get_universe()
        
    print(f"Screening {len(symbols)} symbols...")
    
    results = []
    
    # Default output range: today if not specified?
    # If not specified, return all calculated history?
    # Let's default to no filtering if not specified.
    
    for i, symbol in enumerate(symbols):
        if i % 100 == 0:
            print(f"Processing {i}/{len(symbols)}...")
            
        try:
            # 1. Fetch Data (fetch all history to ensure signal correctness)
            df = load_or_fetch_daily(symbol, cache_dir=cache_dir)
            if df.empty:
                continue
            
            # 2. Calculate Signals
            s_params = signal_params or {}
            c_params = context_params or {}
            df = calculate_volume_signals(df, **s_params)
            df = calculate_context(df, **c_params)
            
            # 2.5 Calculate bullish scoring and reasons
            sc_params = scoring_params or {}
            df = add_bullish_picks_fields(df, config=sc_params)
            
            # 3. Filter for output date range
            mask = pd.Series(True, index=df.index)
            if start_date:
                mask &= (df["date"] >= pd.to_datetime(start_date))
            if end_date:
                mask &= (df["date"] <= pd.to_datetime(end_date))
            
            # 4. Apply value filters
            if filter_params:
                # Turnover filter
                if "min_turnover" in filter_params or "max_turnover" in filter_params:
                    if "turnover" in df.columns:
                        # Exclude NaNs if filtering by turnover
                        mask &= df["turnover"].notna()
                        
                        if "min_turnover" in filter_params:
                            mask &= (df["turnover"] >= filter_params["min_turnover"])
                        if "max_turnover" in filter_params:
                            mask &= (df["turnover"] <= filter_params["max_turnover"])
                    else:
                        # If filtering by turnover but column missing, exclude all
                        mask = pd.Series(False, index=df.index)
                
                # Bullish score filter
                if "min_bullish_score" in filter_params:
                    if "bullish_score" in df.columns:
                        mask &= (df["bullish_score"] >= filter_params["min_bullish_score"])
                    # If column missing, no filtering (keep all)
                
            df_out = df[mask].copy()
            
            if df_out.empty:
                continue
                
            df_out["symbol"] = symbol
            results.append(df_out)
            
        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            
    if not results:
        print("No results found.")
        return pd.DataFrame()
        
    final_df = pd.concat(results, ignore_index=True)
    
    # Apply Top-N filter if requested
    if filter_params and "pick_top_n" in filter_params:
        top_n = int(filter_params["pick_top_n"])
        print(f"Selecting top {top_n} bullish picks from latest day...")
        final_df = select_latest_top_picks(final_df, top_n)
    
    # Reorder columns
    base_cols = ["symbol", "date", "open", "high", "low", "close", "volume"]
    if "close_qfq" in final_df.columns:
        base_cols.append("close_qfq")
        
    # Add signal columns
    signal_cols = [c for c in final_df.columns if c not in base_cols]
    
    # Ensure all base cols exist
    existing_base_cols = [c for c in base_cols if c in final_df.columns]
    
    final_df = final_df[existing_base_cols + signal_cols]
    
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Saving results to {path}...")
        if path.suffix == ".parquet":
            final_df.to_parquet(path)
        elif path.suffix == ".csv":
            final_df.to_csv(path, index=False)
            
    return final_df
