import pandas as pd

from Config import (
    DRY_RUN,
    LIVE_TRADING,
    MAX_ORDER_DOLLARS,
    MAX_POSITION_WEIGHT_PCT,
    MAX_SECTOR_WEIGHT_PCT
)


def enforce_live_trading_lock():
    if LIVE_TRADING:
        raise Exception(
            "LIVE_TRADING is enabled. V1 is not allowed to trade live."
        )


def apply_order_safety_controls(orders_df):
    safe_orders = orders_df.copy()

    if safe_orders.empty:
        return safe_orders

    safe_orders["safety_status"] = "APPROVED"
    safe_orders["safety_note"] = ""

    for idx, row in safe_orders.iterrows():
        trade_value = float(row.get("estimated_trade_value", 0))

        if trade_value > MAX_ORDER_DOLLARS:
            safe_orders.loc[idx, "safety_status"] = "BLOCKED"
            safe_orders.loc[idx, "safety_note"] = (
                f"Order exceeds max order dollars: {MAX_ORDER_DOLLARS}"
            )

    if DRY_RUN:
        safe_orders["execution_mode"] = "DRY_RUN"
    else:
        safe_orders["execution_mode"] = "PAPER_READY"

    return safe_orders


def filter_executable_safe_orders(orders_df):
    if orders_df.empty:
        return orders_df

    return orders_df[
        (orders_df["action"].isin(["BUY", "SELL"])) &
        (orders_df["safety_status"] == "APPROVED")
    ].copy()


def check_sector_limits(sector_analytics):
    if sector_analytics.empty:
        return pd.DataFrame()

    checks = sector_analytics.copy()
    checks["limit_pct"] = MAX_SECTOR_WEIGHT_PCT
    checks["status"] = checks["portfolio_weight_pct"].apply(
        lambda x: "BREACH" if x > MAX_SECTOR_WEIGHT_PCT else "OK"
    )

    return checks


def check_position_limits(valued_holdings):
    if valued_holdings.empty:
        return pd.DataFrame()

    checks = valued_holdings[[
        "ticker",
        "market_value",
        "portfolio_weight_pct"
    ]].copy()

    checks["limit_pct"] = MAX_POSITION_WEIGHT_PCT
    checks["status"] = checks["portfolio_weight_pct"].apply(
        lambda x: "BREACH" if x > MAX_POSITION_WEIGHT_PCT else "OK"
    )

    return checks