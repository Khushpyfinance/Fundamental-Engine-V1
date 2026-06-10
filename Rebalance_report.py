import pandas as pd


def create_rebalance_report(current_holdings, target_portfolio, portfolio_value):
    current = current_holdings.copy()
    target = target_portfolio.copy()

    if current.empty:
        current = pd.DataFrame(columns=["ticker", "shares", "market_value"])

    current = current[["ticker", "shares", "market_value"]].rename(
        columns={
            "shares": "current_shares",
            "market_value": "current_value"
        }
    )

    target = target[[
        "ticker",
        "target_shares",
        "actual_target_value",
        "target_weight_pct"
    ]].rename(
        columns={
            "actual_target_value": "target_value"
        }
    )

    report = pd.merge(
        current,
        target,
        on="ticker",
        how="outer"
    ).fillna(0)

    report["current_weight_pct"] = (
        report["current_value"] / portfolio_value
    ) * 100

    report["weight_diff_pct"] = (
        report["target_weight_pct"] - report["current_weight_pct"]
    )

    report["share_diff"] = (
        report["target_shares"] - report["current_shares"]
    )

    report["suggested_action"] = report["share_diff"].apply(
        lambda x: "BUY" if x > 0 else "SELL" if x < 0 else "HOLD"
    )

    return report.sort_values("weight_diff_pct", ascending=False)