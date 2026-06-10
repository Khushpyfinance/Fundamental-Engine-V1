import pandas as pd

from Database_manager import get_connection


def load_current_holdings():
    conn = get_connection()

    try:
        holdings = pd.read_sql("SELECT * FROM holdings", conn)
    except Exception:
        holdings = pd.DataFrame(columns=[
            "ticker",
            "shares",
            "avg_cost",
            "last_price",
            "market_value"
        ])

    conn.close()
    return holdings


def save_current_holdings(holdings_df):
    conn = get_connection()

    holdings_df.to_sql(
        "holdings",
        conn,
        if_exists="replace",
        index=False
    )

    conn.close()

    holdings_df.to_csv(
        "Outputs/current_holdings.csv",
        index=False
    )


def save_cash_balance(cash):
    conn = get_connection()

    cash_df = pd.DataFrame([{
        "id": 1,
        "cash": float(cash)
    }])

    cash_df.to_sql(
        "cash_balance",
        conn,
        if_exists="replace",
        index=False
    )

    conn.close()

    cash_df.to_csv(
        "Outputs/cash_balance.csv",
        index=False
    )


def load_cash_balance(starting_cash):
    conn = get_connection()

    try:
        cash_df = pd.read_sql("SELECT * FROM cash_balance LIMIT 1", conn)

        if cash_df.empty:
            holdings_df = pd.read_sql("SELECT * FROM holdings", conn)

            if holdings_df.empty:
                cash = float(starting_cash)
            else:
                invested_value = holdings_df["market_value"].sum()
                cash = float(starting_cash - invested_value)

            save_cash_balance(cash)
        else:
            cash = float(cash_df.loc[0, "cash"])

    except Exception:
        cash = float(starting_cash)
        save_cash_balance(cash)

    conn.close()
    return cash


def execute_sell_orders(holdings, sell_orders, cash):
    total_sell_proceeds = 0

    for _, order in sell_orders.iterrows():
        ticker = order["ticker"]
        trade_shares = int(order["trade_shares"])
        price = float(order["price"])

        if ticker not in holdings.index:
            continue

        old_shares = int(holdings.loc[ticker, "shares"])
        shares_to_sell = min(trade_shares, old_shares)

        if shares_to_sell <= 0:
            continue

        proceeds = shares_to_sell * price
        cash += proceeds
        total_sell_proceeds += proceeds

        new_shares = old_shares - shares_to_sell

        if new_shares <= 0:
            holdings = holdings.drop(index=ticker)
        else:
            holdings.loc[ticker, "shares"] = new_shares
            holdings.loc[ticker, "last_price"] = price
            holdings.loc[ticker, "market_value"] = new_shares * price

    return holdings, cash, total_sell_proceeds


def execute_buy_orders(holdings, buy_orders, cash):
    skipped_buys = []
    total_buy_cost = 0

    for _, order in buy_orders.iterrows():
        ticker = order["ticker"]
        trade_shares = int(order["trade_shares"])
        price = float(order["price"])
        trade_value = trade_shares * price

        if trade_shares <= 0 or price <= 0:
            continue

        if trade_value > cash:
            skipped_buys.append({
                "ticker": ticker,
                "reason": "not_enough_cash",
                "required_cash": trade_value,
                "available_cash": cash
            })
            print(f"Skipping BUY {ticker}: not enough cash.")
            continue

        if ticker in holdings.index:
            old_shares = int(holdings.loc[ticker, "shares"])
            old_avg_cost = float(holdings.loc[ticker, "avg_cost"])

            new_shares = old_shares + trade_shares
            new_avg_cost = (
                (old_shares * old_avg_cost) + trade_value
            ) / new_shares

            holdings.loc[ticker, "shares"] = new_shares
            holdings.loc[ticker, "avg_cost"] = new_avg_cost
            holdings.loc[ticker, "last_price"] = price
            holdings.loc[ticker, "market_value"] = new_shares * price

        else:
            holdings.loc[ticker] = {
                "ticker": ticker,
                "shares": trade_shares,
                "avg_cost": price,
                "last_price": price,
                "market_value": trade_value
            }

        cash -= trade_value
        total_buy_cost += trade_value

    return holdings, cash, skipped_buys, total_buy_cost


def update_holdings_from_orders(current_holdings, orders_df, starting_cash):
    cash = load_cash_balance(starting_cash)
    starting_cash_available = cash

    holdings = current_holdings.copy()

    if holdings.empty:
        holdings = pd.DataFrame(columns=[
            "ticker",
            "shares",
            "avg_cost",
            "last_price",
            "market_value"
        ])

    holdings = holdings.set_index("ticker", drop=False)

    executable_orders = orders_df[
        orders_df["action"].isin(["BUY", "SELL"])
    ].copy()

    if "safety_status" in executable_orders.columns:
        executable_orders = executable_orders[
            executable_orders["safety_status"] == "APPROVED"
        ].copy()

    sell_orders = executable_orders[
        executable_orders["action"] == "SELL"
    ].copy()

    buy_orders = executable_orders[
        executable_orders["action"] == "BUY"
    ].copy()

    print(f"Starting execution cash: ${cash:,.2f}")

    print(f"Executing {len(sell_orders)} sell orders first...")
    holdings, cash, total_sell_proceeds = execute_sell_orders(
        holdings,
        sell_orders,
        cash
    )

    print(f"Cash after sells: ${cash:,.2f}")
    print(f"Total sell proceeds: ${total_sell_proceeds:,.2f}")

    print(f"Executing {len(buy_orders)} buy orders after sells...")
    holdings, cash, skipped_buys, total_buy_cost = execute_buy_orders(
        holdings,
        buy_orders,
        cash
    )

    print(f"Total buy cost: ${total_buy_cost:,.2f}")
    print(f"Ending execution cash: ${cash:,.2f}")

    execution_summary = pd.DataFrame([{
        "starting_cash": starting_cash_available,
        "total_sell_proceeds": total_sell_proceeds,
        "cash_after_sells": starting_cash_available + total_sell_proceeds,
        "total_buy_cost": total_buy_cost,
        "ending_cash": cash,
        "skipped_buy_count": len(skipped_buys)
    }])

    execution_summary.to_csv(
        "Outputs/execution_cash_summary.csv",
        index=False
    )

    if skipped_buys:
        pd.DataFrame(skipped_buys).to_csv(
            "Outputs/skipped_buys.csv",
            index=False
        )
    else:
        pd.DataFrame(columns=[
            "ticker",
            "reason",
            "required_cash",
            "available_cash"
        ]).to_csv(
            "Outputs/skipped_buys.csv",
            index=False
        )

    holdings = holdings.reset_index(drop=True)

    save_current_holdings(holdings)
    save_cash_balance(cash)

    return holdings, cash