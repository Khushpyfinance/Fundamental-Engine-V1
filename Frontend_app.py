import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "Database/fundamental_engine.db"

st.set_page_config(
    page_title="Fundamental Engine V1",
    layout="wide"
)


def load_table(table_name):
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def latest_row(df):
    if df.empty:
        return None
    return df.tail(1).iloc[0]


st.title("Fundamental Engine V1 Dashboard")

portfolio_summary = load_table("portfolio_summary")
portfolio_analytics = load_table("portfolio_analytics")
performance_metrics = load_table("performance_metrics")
benchmark_history = load_table("benchmark_history")
sector_analytics = load_table("sector_analytics")
industry_analytics = load_table("industry_analytics")
target_portfolio = load_table("target_portfolio")
holdings = load_table("holdings")
orders = load_table("orders")
rebalance_report = load_table("rebalance_report")
trade_analysis = load_table("trade_analysis")
trade_log = load_table("trade_log")
sector_limit_checks = load_table("sector_limit_checks")
position_limit_checks = load_table("position_limit_checks")


summary = latest_row(portfolio_summary)

if summary is not None:
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Portfolio Value",
        f"${summary.get('portfolio_value', 0):,.2f}"
    )

    col2.metric(
        "Cash %",
        f"{summary.get('cash_pct', 0):.2f}%"
    )

    col3.metric(
        "Alpha vs SPY",
        f"{summary.get('alpha_pct', 0):.2f}%"
    )

    col4.metric(
        "Max Drawdown",
        f"{summary.get('max_drawdown_pct', 0):.2f}%"
    )


st.divider()

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview",
    "Risk & Sectors",
    "Portfolio",
    "Rebalance",
    "Trades",
    "Raw Tables"
])


with tab1:
    st.subheader("Performance History")

    if not benchmark_history.empty:
        chart_df = benchmark_history.copy()
        chart_df["timestamp"] = pd.to_datetime(chart_df["timestamp"])
        chart_df = chart_df.set_index("timestamp")

        st.line_chart(
            chart_df[["portfolio_value", "spy_value"]]
        )

    st.subheader("Performance Metrics")
    st.dataframe(performance_metrics.tail(10), use_container_width=True)

    st.subheader("Portfolio Summary")
    st.dataframe(portfolio_summary.tail(10), use_container_width=True)


with tab2:
    st.subheader("Sector Exposure")

    if not sector_analytics.empty:
        sector_latest = sector_analytics.copy()
        st.bar_chart(
            sector_latest.set_index("sector")["portfolio_weight_pct"]
        )

    st.subheader("Sector Limit Checks")
    st.dataframe(sector_limit_checks, use_container_width=True)

    st.subheader("Position Limit Checks")
    st.dataframe(position_limit_checks, use_container_width=True)

    st.subheader("Industry Exposure")
    st.dataframe(industry_analytics, use_container_width=True)


with tab3:
    st.subheader("Current Holdings")
    st.dataframe(holdings, use_container_width=True)

    st.subheader("Target Portfolio")
    st.dataframe(target_portfolio, use_container_width=True)

    if not holdings.empty:
        st.subheader("Current Holdings by Market Value")
        chart_holdings = holdings.copy()
        st.bar_chart(
            chart_holdings.set_index("ticker")["market_value"]
        )


with tab4:
    st.subheader("Rebalance Report")
    st.dataframe(rebalance_report, use_container_width=True)

    st.subheader("Generated Orders")
    st.dataframe(orders, use_container_width=True)

    st.subheader("Trade Analysis")
    st.dataframe(trade_analysis.tail(10), use_container_width=True)


with tab5:
    st.subheader("Trade Log")
    st.dataframe(trade_log, use_container_width=True)

    if not trade_log.empty:
        st.subheader("Trade Value by Ticker")
        trade_chart = trade_log.copy()
        st.bar_chart(
            trade_chart.groupby("ticker")["estimated_trade_value"].sum()
        )


with tab6:
    table_choice = st.selectbox(
        "Choose table",
        [
            "portfolio_summary",
            "portfolio_analytics",
            "performance_metrics",
            "benchmark_history",
            "sector_analytics",
            "industry_analytics",
            "target_portfolio",
            "holdings",
            "orders",
            "rebalance_report",
            "trade_analysis",
            "trade_log",
            "sector_limit_checks",
            "position_limit_checks"
        ]
    )

    table_map = {
        "portfolio_summary": portfolio_summary,
        "portfolio_analytics": portfolio_analytics,
        "performance_metrics": performance_metrics,
        "benchmark_history": benchmark_history,
        "sector_analytics": sector_analytics,
        "industry_analytics": industry_analytics,
        "target_portfolio": target_portfolio,
        "holdings": holdings,
        "orders": orders,
        "rebalance_report": rebalance_report,
        "trade_analysis": trade_analysis,
        "trade_log": trade_log,
        "sector_limit_checks": sector_limit_checks,
        "position_limit_checks": position_limit_checks
    }

    st.dataframe(table_map[table_choice], use_container_width=True)