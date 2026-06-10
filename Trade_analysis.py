import pandas as pd


def calculate_trade_analysis(orders_df, portfolio_value):
    executable = orders_df[orders_df["action"].isin(["BUY", "SELL"])].copy()

    if executable.empty:
        return pd.DataFrame([{
            "buy_count": 0,
            "sell_count": 0,
            "total_buy_value": 0,
            "total_sell_value": 0,
            "gross_trade_value": 0,
            "one_way_turnover_pct": 0,
            "gross_turnover_pct": 0,
            "estimated_total_slippage": 0,
            "estimated_total_commission": 0,
            "estimated_total_trade_cost": 0,
            "estimated_trade_cost_pct": 0
        }])

    total_buy_value = executable.loc[
        executable["action"] == "BUY",
        "estimated_trade_value"
    ].sum()

    total_sell_value = executable.loc[
        executable["action"] == "SELL",
        "estimated_trade_value"
    ].sum()

    gross_trade_value = total_buy_value + total_sell_value

    one_way_turnover = min(total_buy_value, total_sell_value)

    total_slippage = executable["estimated_slippage"].sum()
    total_commission = executable["estimated_commission"].sum()
    total_cost = executable["estimated_total_trade_cost"].sum()

    return pd.DataFrame([{
        "buy_count": int((executable["action"] == "BUY").sum()),
        "sell_count": int((executable["action"] == "SELL").sum()),
        "total_buy_value": total_buy_value,
        "total_sell_value": total_sell_value,
        "gross_trade_value": gross_trade_value,
        "one_way_turnover_pct": (one_way_turnover / portfolio_value) * 100 if portfolio_value else 0,
        "gross_turnover_pct": (gross_trade_value / portfolio_value) * 100 if portfolio_value else 0,
        "estimated_total_slippage": total_slippage,
        "estimated_total_commission": total_commission,
        "estimated_total_trade_cost": total_cost,
        "estimated_trade_cost_pct": (total_cost / portfolio_value) * 100 if portfolio_value else 0
    }])