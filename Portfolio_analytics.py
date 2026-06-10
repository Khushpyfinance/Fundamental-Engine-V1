import pandas as pd


def calculate_portfolio_analytics(
    valued_holdings,
    cash,
    portfolio_value,
    orders_df
):
    if valued_holdings.empty:
        return pd.DataFrame([{
            "portfolio_value": portfolio_value,
            "cash": cash,
            "cash_pct": 100,
            "invested_value": 0,
            "invested_pct": 0,
            "position_count": 0,
            "largest_position_ticker": None,
            "largest_position_pct": 0,
            "top_5_concentration_pct": 0,
            "buy_count": 0,
            "sell_count": 0,
            "hold_count": 0,
            "turnover_dollars": 0,
            "turnover_pct": 0
        }])

    holdings = valued_holdings.copy()

    invested_value = holdings["market_value"].sum()

    largest_position = holdings.sort_values(
        "portfolio_weight_pct",
        ascending=False
    ).iloc[0]

    top_5_concentration_pct = (
        holdings.sort_values("portfolio_weight_pct", ascending=False)
        .head(5)["portfolio_weight_pct"]
        .sum()
    )

    executable_orders = orders_df[orders_df["action"].isin(["BUY", "SELL"])]

    turnover_dollars = executable_orders["estimated_trade_value"].sum()

    analytics = {
        "portfolio_value": portfolio_value,
        "cash": cash,
        "cash_pct": (cash / portfolio_value) * 100 if portfolio_value else 0,
        "invested_value": invested_value,
        "invested_pct": (invested_value / portfolio_value) * 100 if portfolio_value else 0,
        "position_count": len(holdings),
        "largest_position_ticker": largest_position["ticker"],
        "largest_position_pct": largest_position["portfolio_weight_pct"],
        "top_5_concentration_pct": top_5_concentration_pct,
        "buy_count": int((orders_df["action"] == "BUY").sum()),
        "sell_count": int((orders_df["action"] == "SELL").sum()),
        "hold_count": int((orders_df["action"] == "HOLD").sum()),
        "turnover_dollars": turnover_dollars,
        "turnover_pct": (turnover_dollars / portfolio_value) * 100 if portfolio_value else 0,
        "avg_position_weight_pct": holdings["portfolio_weight_pct"].mean(),
        "median_position_weight_pct": holdings["portfolio_weight_pct"].median(),
        "unrealized_gain_loss": holdings["unrealized_gain_loss"].sum(),
        "unrealized_gain_loss_pct": (
            holdings["unrealized_gain_loss"].sum() / holdings["cost_basis"].sum()
        ) * 100 if holdings["cost_basis"].sum() else 0
    }

    return pd.DataFrame([analytics])