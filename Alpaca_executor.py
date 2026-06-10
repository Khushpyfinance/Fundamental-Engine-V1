import os
import pandas as pd

from dotenv import load_dotenv, find_dotenv

from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

env_path = find_dotenv()

print("Loaded .env from:", env_path)

load_dotenv(env_path, override=True)

api_key = os.getenv("ALPACA_API_KEY")
secret_key = os.getenv("ALPACA_SECRET_KEY")

print(
    "API Key Loaded:",
    api_key[:6] + "..." if api_key else "Missing"
)

print(
    "Secret Exists:",
    secret_key is not None
)

class AlpacaPaperExecutor:
    def __init__(self):
        api_key = os.getenv("ALPACA_API_KEY")
        secret_key = os.getenv("ALPACA_SECRET_KEY")
        paper = os.getenv("ALPACA_PAPER", "true").lower() == "true"

        if not api_key or not secret_key:
            raise ValueError("Missing Alpaca API keys in .env file.")

        if not paper:
            raise ValueError("Blocked: Alpaca executor only allows paper mode.")

        self.client = TradingClient(
            api_key,
            secret_key,
            paper=True
        )

    def submit_test_buy_order(self, symbol, qty):
        order_request = MarketOrderRequest(
            symbol=symbol,
            qty=qty,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY
        )

        order = self.client.submit_order(order_request)

        print("\nTEST PAPER ORDER SUBMITTED")
        print(f"Symbol: {symbol}")
        print(f"Quantity: {qty}")
        print(f"Order ID: {order.id}")
        print(f"Status: {order.status}")

        return order

    def check_account(self):
        account = self.client.get_account()

        print("\nConnected to Alpaca Paper Account")
        print(f"Account Status: {account.status}")
        print(f"Buying Power: ${float(account.buying_power):,.2f}")
        print(f"Portfolio Value: ${float(account.portfolio_value):,.2f}")

        return account

    def preview_orders(self, orders_df):
        executable = orders_df[
            orders_df["action"].isin(["BUY", "SELL"])
        ].copy()

        if "safety_status" in executable.columns:
            executable = executable[
                executable["safety_status"] == "APPROVED"
            ]

        if executable.empty:
            print("\nNo Alpaca paper orders to preview.")
            return executable

        print("\nAlpaca Paper Order Preview:")

        for _, row in executable.iterrows():
            print(
                f"{row['action']} {int(row['trade_shares'])} "
                f"{row['ticker']} estimated value "
                f"${row['estimated_trade_value']:,.2f}"
            )

        return executable

    def submit_orders(self, orders_df, actually_submit=False):
        executable = self.preview_orders(orders_df)

        if executable.empty:
            return pd.DataFrame()

        if not actually_submit:
            print("\nSUBMIT_ORDERS_TO_ALPACA is False.")
            print("Orders previewed only. Nothing sent to Alpaca.")
            return pd.DataFrame()

        submitted_orders = []

        print("\nSubmitting orders to Alpaca Paper API...")

        for _, row in executable.iterrows():
            ticker = row["ticker"]
            qty = int(row["trade_shares"])
            action = row["action"]

            if qty <= 0:
                continue

            side = OrderSide.BUY if action == "BUY" else OrderSide.SELL

            order_request = MarketOrderRequest(
                symbol=ticker,
                qty=qty,
                side=side,
                time_in_force=TimeInForce.DAY
            )

            try:
                order = self.client.submit_order(order_request)

                print(
                    f"Submitted {action} {qty} {ticker} | "
                    f"Order ID: {order.id} | Status: {order.status}"
                )

                submitted_orders.append({
                    "ticker": ticker,
                    "action": action,
                    "qty": qty,
                    "alpaca_order_id": str(order.id),
                    "status": str(order.status),
                    "submitted_at": str(order.submitted_at)
                })

            except Exception as e:
                print(f"FAILED {action} {qty} {ticker}: {e}")

                submitted_orders.append({
                    "ticker": ticker,
                    "action": action,
                    "qty": qty,
                    "alpaca_order_id": None,
                    "status": "FAILED",
                    "submitted_at": None,
                    "error": str(e)
                })

        submitted_df = pd.DataFrame(submitted_orders)
        submitted_df.to_csv("Outputs/alpaca_submitted_orders.csv", index=False)

        return submitted_df

    def get_positions(self):
        positions = self.client.get_all_positions()

        rows = []

        for p in positions:
            rows.append({
                "ticker": p.symbol,
                "qty": float(p.qty),
                "market_value": float(p.market_value),
                "avg_entry_price": float(p.avg_entry_price),
                "unrealized_pl": float(p.unrealized_pl),
                "unrealized_plpc": float(p.unrealized_plpc)
            })

        df = pd.DataFrame(rows)
        df.to_csv("Outputs/alpaca_positions.csv", index=False)

        print("\nAlpaca Current Positions:")
        print(df)

        return df

