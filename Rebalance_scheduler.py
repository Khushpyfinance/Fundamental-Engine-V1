import os
from datetime import datetime, timedelta
import pandas as pd

from Config import REBALANCE_FREQUENCY_DAYS, FORCE_REBALANCE

REBALANCE_STATE_PATH = "Outputs/rebalance_state.csv"


def load_last_rebalance_date():
    if not os.path.exists(REBALANCE_STATE_PATH):
        return None

    state = pd.read_csv(REBALANCE_STATE_PATH)

    if state.empty or "last_rebalance_date" not in state.columns:
        return None

    return pd.to_datetime(state.loc[0, "last_rebalance_date"])


def save_rebalance_date():
    today = datetime.now()

    pd.DataFrame([{
        "last_rebalance_date": today.strftime("%Y-%m-%d %H:%M:%S")
    }]).to_csv(REBALANCE_STATE_PATH, index=False)


def is_rebalance_due():
    if FORCE_REBALANCE:
        return True, "Force rebalance enabled."

    last_rebalance_date = load_last_rebalance_date()

    if last_rebalance_date is None:
        return True, "No previous rebalance found."

    next_rebalance_date = last_rebalance_date + timedelta(
        days=REBALANCE_FREQUENCY_DAYS
    )

    if datetime.now() >= next_rebalance_date:
        return True, "Scheduled rebalance is due."

    return False, f"Next rebalance due after {next_rebalance_date}."