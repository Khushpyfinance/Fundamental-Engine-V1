import pandas as pd


ALPACA_POSITION_COLUMNS = [
    "ticker",
    "alpaca_qty",
    "alpaca_market_value",
    "alpaca_avg_entry_price",
    "alpaca_unrealized_pl",
    "alpaca_unrealized_plpc",
]


ENGINE_HOLDINGS_COLUMNS = [
    "ticker",
    "shares",
    "avg_cost",
    "last_price",
    "market_value",
]


def get_alpaca_positions_df(alpaca_executor):
    positions = alpaca_executor.client.get_all_positions()

    rows = []

    for p in positions:
        rows.append({
            "ticker": p.symbol,
            "alpaca_qty": int(float(p.qty)),
            "alpaca_market_value": float(p.market_value),
            "alpaca_avg_entry_price": float(p.avg_entry_price),
            "alpaca_unrealized_pl": float(p.unrealized_pl),
            "alpaca_unrealized_plpc": float(p.unrealized_plpc),
        })

    return pd.DataFrame(rows, columns=ALPACA_POSITION_COLUMNS)


def convert_alpaca_positions_to_engine_holdings(alpaca_positions):
    if alpaca_positions.empty:
        return pd.DataFrame(columns=ENGINE_HOLDINGS_COLUMNS)

    holdings = alpaca_positions.copy()

    holdings["shares"] = holdings["alpaca_qty"].astype(int)
    holdings["avg_cost"] = holdings["alpaca_avg_entry_price"]
    holdings["market_value"] = holdings["alpaca_market_value"]

    holdings["last_price"] = (
        holdings["market_value"] / holdings["shares"]
    )

    return holdings[ENGINE_HOLDINGS_COLUMNS]


def reconcile_engine_vs_alpaca(engine_holdings, alpaca_positions):
    if engine_holdings.empty:
        engine = pd.DataFrame(columns=[
            "ticker",
            "engine_qty",
            "engine_market_value",
        ])
    else:
        engine = engine_holdings[[
            "ticker",
            "shares",
            "market_value"
        ]].rename(
            columns={
                "shares": "engine_qty",
                "market_value": "engine_market_value",
            }
        )

    if alpaca_positions.empty:
        alpaca = pd.DataFrame(columns=ALPACA_POSITION_COLUMNS)
    else:
        alpaca = alpaca_positions.copy()

    comparison = pd.merge(
        engine,
        alpaca,
        on="ticker",
        how="outer"
    ).fillna(0)

    comparison["engine_qty"] = comparison["engine_qty"].astype(int)
    comparison["alpaca_qty"] = comparison["alpaca_qty"].astype(int)

    comparison["share_difference"] = (
        comparison["engine_qty"] - comparison["alpaca_qty"]
    )

    comparison["market_value_difference"] = (
        comparison["engine_market_value"] -
        comparison["alpaca_market_value"]
    )

    comparison["sync_status"] = comparison["share_difference"].apply(
        lambda x: "MATCH" if x == 0 else "MISMATCH"
    )

    return comparison.sort_values(
        ["sync_status", "ticker"],
        ascending=[False, True]
    )


def block_invalid_alpaca_sells(orders_df, alpaca_positions):
    orders = orders_df.copy()

    if alpaca_positions.empty:
        alpaca_qty_map = {}
    else:
        alpaca_qty_map = (
            alpaca_positions.set_index("ticker")["alpaca_qty"]
            .to_dict()
        )

    blocked_count = 0

    for idx, row in orders.iterrows():
        if row["action"] != "SELL":
            continue

        ticker = row["ticker"]
        trade_shares = int(row["trade_shares"])
        alpaca_qty = int(alpaca_qty_map.get(ticker, 0))

        if trade_shares > alpaca_qty:
            orders.loc[idx, "safety_status"] = "BLOCKED"
            orders.loc[idx, "safety_note"] = (
                f"Blocked Alpaca SELL: engine wants to sell "
                f"{trade_shares}, but Alpaca only has "
                f"{alpaca_qty} shares."
            )
            blocked_count += 1

    print(f"Blocked invalid Alpaca sells: {blocked_count}")

    return orders