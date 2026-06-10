import pandas as pd


def create_portfolio_summary(
    portfolio_value,
    invested_value,
    cash,
    valued_holdings,
    sector_analytics,
    performance_metrics,
    benchmark_history
):
    if valued_holdings.empty:
        largest_position_ticker = None
        largest_position_pct = 0
        position_count = 0
    else:
        largest_position = valued_holdings.sort_values(
            "portfolio_weight_pct",
            ascending=False
        ).iloc[0]

        largest_position_ticker = largest_position["ticker"]
        largest_position_pct = largest_position["portfolio_weight_pct"]
        position_count = len(valued_holdings)

    if sector_analytics.empty:
        largest_sector = None
        largest_sector_pct = 0
    else:
        top_sector = sector_analytics.sort_values(
            "portfolio_weight_pct",
            ascending=False
        ).iloc[0]

        largest_sector = top_sector["sector"]
        largest_sector_pct = top_sector["portfolio_weight_pct"]

    latest_perf = (
        performance_metrics.iloc[-1].to_dict()
        if not performance_metrics.empty
        else {}
    )

    latest_benchmark = (
        benchmark_history.iloc[-1].to_dict()
        if not benchmark_history.empty
        else {}
    )

    summary = {
        "portfolio_value": portfolio_value,
        "invested_value": invested_value,
        "cash": cash,
        "cash_pct": (cash / portfolio_value) * 100 if portfolio_value else 0,
        "position_count": position_count,
        "largest_position_ticker": largest_position_ticker,
        "largest_position_pct": largest_position_pct,
        "largest_sector": largest_sector,
        "largest_sector_pct": largest_sector_pct,
        "total_return_pct": latest_perf.get("total_return_pct", 0),
        "max_drawdown_pct": latest_perf.get("max_drawdown_pct", 0),
        "spy_return_pct": latest_benchmark.get("spy_return_pct", 0),
        "alpha_pct": latest_benchmark.get("alpha_pct", 0),
    }

    return pd.DataFrame([summary])