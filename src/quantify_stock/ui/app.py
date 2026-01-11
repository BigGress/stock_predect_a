import streamlit as st
import pandas as pd
import datetime
import mplfinance as mpf
from quantify_stock.screener.run import run_screener
from quantify_stock.data.daily_bars import load_or_fetch_daily
from quantify_stock.signals.volume_rules import calculate_volume_signals

st.set_page_config(
    page_title="Quantify Stock UI",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Quantify Stock - Signal Screener")

if "screener_result" not in st.session_state:
    st.session_state.screener_result = None
if "run_params" not in st.session_state:
    st.session_state.run_params = {}

# Sidebar - Parameters
with st.sidebar:
    st.header("Parameters")
    
    # 1. Universe
    st.subheader("Universe")
    universe_type = st.radio("Type", ["All A-Shares", "Custom Symbols"], index=0)
    custom_symbols = ""
    if universe_type == "Custom Symbols":
        custom_symbols = st.text_area("Symbols (comma/space separated)", "000001.SZ, 600000.SH")
        
    # 2. Date Range
    st.subheader("Date Range")
    today = datetime.date.today()
    default_start = today - datetime.timedelta(days=30)
    
    start_date = st.date_input("Start Date", default_start)
    end_date = st.date_input("End Date", today)
    
    # 3. Signal Parameters
    st.subheader("Volume Signals")
    high_vol_mult = st.number_input("High Volume Multiplier", value=1.5, step=0.1)
    double_vol_mult = st.number_input("Double Volume Multiplier", value=1.9, step=0.1)
    
    # 4. Run
    run_btn = st.button("Run Screener", type="primary")

# Execution Logic
if run_btn:
    status_container = st.container()
    with status_container:
        st.info("Preparing execution...")
        
        symbols = None
        if universe_type == "Custom Symbols":
            raw = custom_symbols.replace(",", " ").split()
            symbols = [s.strip() for s in raw if s.strip()]
            
        s_str = start_date.strftime("%Y%m%d")
        e_str = end_date.strftime("%Y%m%d")
        
        signal_params = {
            "high_volume_multiplier": high_vol_mult,
            "double_volume_multiplier": double_vol_mult,
        }
        
        try:
            with st.spinner("Running screener... This may take a while."):
                df = run_screener(
                    symbols=symbols,
                    start_date=s_str,
                    end_date=e_str,
                    signal_params=signal_params
                )
            
            st.session_state.screener_result = df
            st.session_state.run_params = {
                "start_date": s_str,
                "end_date": e_str,
                "signal_params": signal_params
            }
                
        except Exception as e:
            st.error(f"Execution failed: {e}")

# Display Logic
if st.session_state.screener_result is not None:
    df = st.session_state.screener_result
    run_params = st.session_state.run_params
    
    st.divider()
    st.subheader("Screening Results")
    
    if df.empty:
        st.warning("No results found matching criteria.")
    else:
        st.success(f"Found {len(df)} records.")
        
        # Export & Metadata
        col_d1, col_d2 = st.columns([1, 4])
        with col_d1:
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"screener_results_{run_params['start_date']}_{run_params['end_date']}.csv",
                mime="text/csv",
            )
        with col_d2:
            with st.expander("Show Reproduction Metadata"):
                st.json(run_params)

        st.dataframe(df)
        
        st.divider()
        st.subheader("Detail Inspection")
        
        res_symbols = sorted(df['symbol'].unique().tolist())
        col1, col2 = st.columns([1, 3])
        
        with col1:
            selected_symbol = st.selectbox("Select Symbol", res_symbols)
            
        if selected_symbol:
            try:
                # Re-fetch for visualization context
                full_df = load_or_fetch_daily(selected_symbol)
                # Re-calculate signals using SAME params
                full_df = calculate_volume_signals(full_df, **run_params["signal_params"])
                
                # Viz Range: Start - 60 days to End + 5 days
                viz_start = pd.to_datetime(run_params["start_date"]) - pd.Timedelta(days=60)
                viz_end = pd.to_datetime(run_params["end_date"]) + pd.Timedelta(days=5)
                
                mask = (full_df["date"] >= viz_start) & (full_df["date"] <= viz_end)
                viz_df = full_df[mask].copy()
                
                if viz_df.empty:
                    st.warning("No data in visualization range.")
                else:
                    viz_df.set_index("date", inplace=True)
                    viz_df.index.name = "Date"
                    
                    # Prepare plots
                    add_plots = []
                    # Mark Double Volume
                    if "double_vol" in viz_df.columns:
                        sig = viz_df["low"] * 0.98
                        sig[~viz_df["double_vol"]] = float('nan')
                        if not sig.isna().all():
                            add_plots.append(mpf.make_addplot(sig, type='scatter', markersize=50, marker='^', color='r', label='Dbl Vol'))
                            
                    fig, ax = mpf.plot(
                        viz_df,
                        type='candle',
                        volume=True,
                        mav=(5, 10, 20),
                        addplot=add_plots,
                        style='yahoo',
                        returnfig=True,
                        title=f"{selected_symbol}",
                        figsize=(12, 8)
                    )
                    st.pyplot(fig)
                    
            except Exception as e:
                st.error(f"Viz Error: {e}")

else:
    if not run_btn:
        st.markdown("### Welcome\nSelect parameters on the left and click **Run Screener**.")
