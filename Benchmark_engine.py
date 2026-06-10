import os
from datetime import datetime

import pandas as pd
import yfinance as yf

BENCHMARK_PATH = "Outputs/benchmark_history.csv"
BENCHMARK_STATE_PATH = "Outputs/benchmark_state.csv"
BENCHMARK_TICKER = "SPY"


def get_benchmark_price(ticker=BENCHMARK_TICKER):
    try:
        data = yf.download(
            ticker,
            period="5d",
            interval="1d",
            progress=False,
            auto_adjust=False
        )

        if data.empty:
            raise ValueError("No benchmark data returned.")

        close_data = data["Close"].dropna()

        if isinstance(close_data, pd.DataFrame):
            price = float(close_data.iloc[-1, 0])
        else:
            price = float(close_data.iloc[-1])
    
        return price

    except Exception as e:
        print(f"Benchmark price fetch failed: {e}")

        if os.path.exists(BENCHMARK_STATE_PATH):
            state = pd.read_csv(BENCHMARK_STATE_PATH)

            if "last_known_price" in state.columns:
                fallback_price = float(state.loc[0, "last_known_price"])
                print(f"Using cached SPY price: {fallback_price}")
                return fallback_price

        raise ValueError("Could not retrieve or fallback benchmark price.")


def initialize_benchmark(starting_cash):
    benchmark_price = get_benchmark_price()
    benchmark_shares = starting_cash / benchmark_price

    state = {
        "benchmark_ticker": BENCHMARK_TICKER,
        "benchmark_start_price": benchmark_price,
        "benchmark_shares": benchmark_shares,
        "last_known_price": benchmark_price
    }

    pd.DataFrame([state]).to_csv(BENCHMARK_STATE_PATH, index=False)

    return state


def load_or_create_benchmark_state(starting_cash):
    if os.path.exists(BENCHMARK_STATE_PATH):
        return pd.read_csv(BENCHMARK_STATE_PATH).iloc[0].to_dict()

    return initialize_benchmark(starting_cash)


def record_benchmark_performance(portfolio_value, starting_cash):
    state = load_or_create_benchmark_state(starting_cash)

    current_spy_price = get_benchmark_price()
    spy_value = float(state["benchmark_shares"]) * current_spy_price

    engine_return_pct = ((portfolio_value / starting_cash) - 1) * 100
    spy_return_pct = ((spy_value / starting_cash) - 1) * 100
    alpha_pct = engine_return_pct - spy_return_pct

    row = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "portfolio_value": portfolio_value,
        "spy_value": spy_value,
        "engine_return_pct": engine_return_pct,
        "spy_return_pct": spy_return_pct,
        "alpha_pct": alpha_pct,
        "spy_current_price": current_spy_price
    }

    state["last_known_price"] = current_spy_price
    pd.DataFrame([state]).to_csv(BENCHMARK_STATE_PATH, index=False)

    if os.path.exists(BENCHMARK_PATH):
        history = pd.read_csv(BENCHMARK_PATH)
        history = pd.concat([history, pd.DataFrame([row])], ignore_index=True)
    else:
        history = pd.DataFrame([row])

    history.to_csv(BENCHMARK_PATH, index=False)

    return history