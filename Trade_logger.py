from datetime import datetime
import uuid
import pandas as pd

from Database_manager import append_dataframe


def get_rebalance_cycle():
    return datetime.now().strftime("RB-%Y%m%d-%H%M%S")


def log_executed_trades(orders_df):
    executable_orders = orders_df[
        orders_df["action"].isin(["BUY", "SELL"])
    ].copy()

    if executable_orders.empty:
        print("No executed trades to log.")
        return executable_orders

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rebalance_cycle = get_rebalance_cycle()

    executable_orders["trade_id"] = [
        str(uuid.uuid4()) for _ in range(len(executable_orders))
    ]

    executable_orders["timestamp"] = timestamp
    executable_orders["rebalance_cycle"] = rebalance_cycle

    expected_columns = [
        "trade_id",
        "timestamp",
        "rebalance_cycle",
        "ticker",
        "action",
        "current_shares",
        "target_shares",
        "trade_shares",
        "price",
        "estimated_trade_value",
        "estimated_slippage",
        "estimated_commission",
        "estimated_total_trade_cost",
        "drift_pct",
        "reason",
        "safety_status",
        "safety_note",
        "execution_mode"
    ]

    for col in expected_columns:
        if col not in executable_orders.columns:
            executable_orders[col] = None

    trade_log = executable_orders[expected_columns]

    append_dataframe("trade_log", trade_log)

    trade_log.to_csv(
        "Outputs/latest_trade_log.csv",
        index=False
    )

    print(f"Logged {len(trade_log)} executed trades.")
    print(f"Rebalance Cycle: {rebalance_cycle}")

    return trade_log