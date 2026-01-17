import streamlit as st
import pandas as pd
import datetime
import mplfinance as mpf
from quantify_stock.screener.run import run_screener
from quantify_stock.data.daily_bars import load_or_fetch_daily
from quantify_stock.signals.volume_rules import calculate_volume_signals
from quantify_stock.ui.i18n import t

st.set_page_config(
    page_title=t("page.title"),
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title(t("app.title"))

UNIVERSE_ALL = "all"
UNIVERSE_CUSTOM = "custom"

if "screener_result" not in st.session_state:
    st.session_state.screener_result = None
if "run_params" not in st.session_state:
    st.session_state.run_params = {}

# Sidebar - Parameters
with st.sidebar:
    st.header(t("sidebar.parameters"))

    # 1. Universe
    st.subheader(t("sidebar.universe"))
    universe_type = st.radio(
        t("sidebar.universe.type"),
        [UNIVERSE_ALL, UNIVERSE_CUSTOM],
        index=0,
        format_func=lambda v: t(f"sidebar.universe.{v}"),
    )
    custom_symbols = ""
    if universe_type == UNIVERSE_CUSTOM:
        custom_symbols = st.text_area(t("sidebar.universe.custom_symbols"), "000001.SZ, 600000.SH")

    # 2. Date Range
    st.subheader(t("sidebar.date_range"))
    today = datetime.date.today()
    default_start = today - datetime.timedelta(days=30)
    
    start_date = st.date_input(t("sidebar.start_date"), default_start)
    end_date = st.date_input(t("sidebar.end_date"), today)
    
    # 3. Signal Parameters
    st.subheader(t("sidebar.volume_signals"))
    high_vol_mult = st.number_input(t("sidebar.high_volume_multiplier"), value=1.5, step=0.1)
    double_vol_mult = st.number_input(t("sidebar.double_volume_multiplier"), value=1.9, step=0.1)
    
    # 4. Filter Parameters
    st.subheader(t("sidebar.filter"))
    min_turnover = st.number_input(t("sidebar.min_turnover"), value=5.0, step=0.5)
    max_turnover = st.number_input(t("sidebar.max_turnover"), value=15.0, step=0.5)
    
    # 5. Bullish Filter
    st.divider()
    st.subheader(t("sidebar.bullish_filter"))
    bullish_only = st.checkbox(t("sidebar.bullish_only"), value=True)
    pick_top_n = st.number_input(t("sidebar.pick_top_n"), value=10, step=1, min_value=0)
    
    # 6. Run
    run_btn = st.button(t("sidebar.run"), type="primary")

# Execution Logic
if run_btn:
    status_container = st.container()
    with status_container:
        st.info(t("status.preparing"))
        
        symbols = None
        if universe_type == UNIVERSE_CUSTOM:
            raw = custom_symbols.replace(",", " ").split()
            symbols = [s.strip() for s in raw if s.strip()]
            
        s_str = start_date.strftime("%Y%m%d")
        e_str = end_date.strftime("%Y%m%d")
        
        signal_params = {
            "high_volume_multiplier": high_vol_mult,
            "double_volume_multiplier": double_vol_mult,
        }
        
        filter_params = {
            "min_turnover": min_turnover,
            "max_turnover": max_turnover,
        }
        if bullish_only:
            filter_params["min_bullish_score"] = 1
        if pick_top_n > 0:
            filter_params["pick_top_n"] = pick_top_n
        
        try:
            with st.spinner(t("status.running")):
                df = run_screener(
                    symbols=symbols,
                    start_date=s_str,
                    end_date=e_str,
                    signal_params=signal_params,
                    filter_params=filter_params
                )
            
            st.session_state.screener_result = df
            st.session_state.run_params = {
                "start_date": s_str,
                "end_date": e_str,
                "signal_params": signal_params,
                "filter_params": filter_params
            }
                
        except Exception as e:
            st.error(t("error.execution_failed").format(err=e))

# Display Logic
if st.session_state.screener_result is not None:
    df = st.session_state.screener_result
    run_params = st.session_state.run_params
    
    st.divider()
    st.subheader(t("results.title"))
    
    if df.empty:
        st.warning(t("results.none"))
    else:
        st.success(t("results.found").format(count=len(df)))
        
        # Export & Metadata
        col_d1, col_d2 = st.columns([1, 4])
        with col_d1:
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label=t("results.download_csv"),
                data=csv,
                file_name=f"screener_results_{run_params['start_date']}_{run_params['end_date']}.csv",
                mime="text/csv",
            )
        with col_d2:
            with st.expander(t("results.repro_meta")):
                st.json(run_params)

        # Translate columns for display
        display_df = df.copy()
        display_df.columns = [t(c) for c in display_df.columns]
        st.dataframe(display_df)
        
        st.divider()
        st.subheader(t("detail.title"))
        
        res_symbols = sorted(df['symbol'].unique().tolist())
        col1, col2 = st.columns([1, 3])
        
        with col1:
            selected_symbol = st.selectbox(t("detail.select_symbol"), res_symbols)
            
        if selected_symbol:
            # Show reasons from result
            row = df[df["symbol"] == selected_symbol]
            if not row.empty:
                latest_row = row.sort_values("date").iloc[-1]
                if "bullish_score" in latest_row and "bullish_reasons" in latest_row:
                    c1, c2 = st.columns([1, 4])
                    with c1:
                        st.metric(label=t("bullish_score"), value=int(latest_row["bullish_score"]))
                    with c2:
                        if latest_row["bullish_reasons"]:
                            st.info(f"**{t('detail.bullish_reasons')}**: {latest_row['bullish_reasons']}")
            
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
                    st.warning(t("detail.no_data"))
                else:
                    viz_df.set_index("date", inplace=True)
                    viz_df.index.name = t("plot.date")
                    
                    # Prepare plots
                    add_plots = []
                    # Mark Double Volume
                    if "double_vol" in viz_df.columns:
                        sig = viz_df["low"] * 0.98
                        sig[~viz_df["double_vol"]] = float('nan')
                        if not sig.isna().all():
                            add_plots.append(
                                mpf.make_addplot(
                                    sig,
                                    type='scatter',
                                    markersize=50,
                                    marker='^',
                                    color='r',
                                    label=t("plot.double_vol"),
                                )
                            )
                            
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
                st.error(t("error.viz").format(err=e))

else:
    if not run_btn:
        st.markdown(t("welcome"))
