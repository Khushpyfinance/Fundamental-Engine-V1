import pandas as pd


def value_portfolio(current_holdings, raw_data, cash):
    if current_holdings.empty:
        return pd.DataFrame(), cash, cash

    price_map = raw_data.set_index("ticker")["price"].to_dict()

    holdings = current_holdings.copy()

    holdings["current_price"] = holdings["ticker"].map(price_map)
    holdings["current_price"] = holdings["current_price"].fillna(holdings["last_price"])

    holdings["market_value"] = holdings["shares"] * holdings["current_price"]
    holdings["cost_basis"] = holdings["shares"] * holdings["avg_cost"]
    holdings["unrealized_gain_loss"] = holdings["market_value"] - holdings["cost_basis"]
    holdings["unrealized_gain_loss_pct"] = (
        holdings["unrealized_gain_loss"] / holdings["cost_basis"]
    ) * 100

    invested_value = holdings["market_value"].sum()
    portfolio_value = invested_value + cash

    holdings["portfolio_weight_pct"] = (
        holdings["market_value"] / portfolio_value
    ) * 100

    return holdings, invested_value, portfolio_value