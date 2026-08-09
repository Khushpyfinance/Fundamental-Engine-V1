import os
from datetime import datetime
import pandas as pd

HISTORY_PATH = "Outputs/portfolio_history.csv"


def record_portfolio_history(
    portfolio_value,
    invested_value,
    cash,
    starting_cash
):
    now = datetime.now()

    row = {
        "timestamp": now.strftime("%Y-%m-%d %H:%M:%S"),
        "portfolio_value": portfolio_value,
        "invested_value": invested_value,
        "cash": cash,
        "total_return_dollars": portfolio_value - starting_cash,
        "total_return_pct": ((portfolio_value / starting_cash) - 1) * 100
    }

    if os.path.exists(HISTORY_PATH):
        history = pd.read_csv(HISTORY_PATH)

        if not history.empty:
            previous_value = history.tail(1)["portfolio_value"].iloc[0]
            drop_pct = (portfolio_value - previous_value) / previous_value

            if drop_pct < -0.30:
                print("ABNORMAL PORTFOLIO DROP DETECTED.")
                print("Skipping portfolio history recording.")
                print(f"Previous value: ${previous_value:,.2f}")
                print(f"New value: ${portfolio_value:,.2f}")
                return history

        history = pd.concat([history, pd.DataFrame([row])], ignore_index=True)
    else:
        history = pd.DataFrame([row])

    history.to_csv(HISTORY_PATH, index=False)

    return history