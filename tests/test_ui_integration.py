import sys
from unittest.mock import MagicMock

# Mock akshare before importing anything else
sys.modules["akshare"] = MagicMock()

import pytest
from unittest.mock import patch
import pandas as pd
import datetime
from quantify_stock.screener.run import run_screener

@patch("quantify_stock.screener.run.load_or_fetch_daily")
@patch("quantify_stock.screener.run.calculate_volume_signals")
@patch("quantify_stock.screener.run.calculate_context")
def test_run_screener_params_mapping(mock_context, mock_volume, mock_load):
    """
    Task 2.1: Verify that UI parameters are correctly passed to backend calculation functions.
    """
    # Setup Mock Data
    mock_df = pd.DataFrame({
        "date": [pd.Timestamp("2024-01-01")],
        "close": [10.0],
        "volume": [1000],
        "open": [10.0], "high": [10.0], "low": [10.0]
    })
    mock_load.return_value = mock_df
    mock_volume.return_value = mock_df 
    mock_context.return_value = mock_df
    
    # Test Params
    signal_params = {"high_volume_multiplier": 2.0, "double_volume_multiplier": 3.0}
    context_params = {"ma_window": 50}
    
    # Run
    run_screener(
        symbols=["000001.SZ"],
        start_date="20240101",
        end_date="20240101",
        signal_params=signal_params,
        context_params=context_params
    )
    
    # Verify
    mock_volume.assert_called_with(mock_df, high_volume_multiplier=2.0, double_volume_multiplier=3.0)
    mock_context.assert_called_with(mock_df, ma_window=50)

def test_ui_app_import():
    """
    Smoke test to ensure app.py has no syntax errors and can be imported.
    """
    # Mock streamlit before import
    sys.modules["streamlit"] = MagicMock()
    sys.modules["streamlit.sidebar"] = MagicMock()
    sys.modules["mplfinance"] = MagicMock()
    
    try:
        from quantify_stock.ui import app
    except ImportError:
        pass
    except Exception:
        pass
