import pandas as pd


def calculate_sector_analytics(valued_holdings, raw_data):
    if valued_holdings.empty:
        return pd.DataFrame()

    sector_map = raw_data.set_index("ticker")[["sector", "industry"]].to_dict("index")

    holdings = valued_holdings.copy()

    holdings["sector"] = holdings["ticker"].map(
        lambda ticker: sector_map.get(ticker, {}).get("sector", "Unknown")
    )

    holdings["industry"] = holdings["ticker"].map(
        lambda ticker: sector_map.get(ticker, {}).get("industry", "Unknown")
    )

    sector_summary = (
        holdings.groupby("sector")
        .agg(
            position_count=("ticker", "count"),
            market_value=("market_value", "sum"),
            portfolio_weight_pct=("portfolio_weight_pct", "sum")
        )
        .reset_index()
        .sort_values("portfolio_weight_pct", ascending=False)
    )

    return sector_summary


def calculate_industry_analytics(valued_holdings, raw_data):
    if valued_holdings.empty:
        return pd.DataFrame()

    sector_map = raw_data.set_index("ticker")[["sector", "industry"]].to_dict("index")

    holdings = valued_holdings.copy()

    holdings["sector"] = holdings["ticker"].map(
        lambda ticker: sector_map.get(ticker, {}).get("sector", "Unknown")
    )

    holdings["industry"] = holdings["ticker"].map(
        lambda ticker: sector_map.get(ticker, {}).get("industry", "Unknown")
    )

    industry_summary = (
        holdings.groupby(["sector", "industry"])
        .agg(
            position_count=("ticker", "count"),
            market_value=("market_value", "sum"),
            portfolio_weight_pct=("portfolio_weight_pct", "sum")
        )
        .reset_index()
        .sort_values("portfolio_weight_pct", ascending=False)
    )

    return industry_summary