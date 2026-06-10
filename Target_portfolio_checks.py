import pandas as pd

from Config import MAX_SECTOR_WEIGHT_PCT, MAX_POSITION_WEIGHT_PCT


def check_target_sector_limits(target_portfolio):
    if target_portfolio.empty or "sector" not in target_portfolio.columns:
        return pd.DataFrame()

    sector_checks = (
        target_portfolio.groupby("sector")
        .agg(
            position_count=("ticker", "count"),
            target_value=("actual_target_value", "sum"),
            target_weight_pct=("target_weight_pct", "sum")
        )
        .reset_index()
        .sort_values("target_weight_pct", ascending=False)
    )

    sector_checks["limit_pct"] = MAX_SECTOR_WEIGHT_PCT
    sector_checks["status"] = sector_checks["target_weight_pct"].apply(
        lambda x: "BREACH" if x > MAX_SECTOR_WEIGHT_PCT else "OK"
    )

    return sector_checks


def check_target_position_limits(target_portfolio):
    if target_portfolio.empty:
        return pd.DataFrame()

    checks = target_portfolio[[
        "ticker",
        "actual_target_value",
        "target_weight_pct"
    ]].copy()

    checks["limit_pct"] = MAX_POSITION_WEIGHT_PCT
    checks["status"] = checks["target_weight_pct"].apply(
        lambda x: "BREACH" if x > MAX_POSITION_WEIGHT_PCT else "OK"
    )

    return checks.sort_values("target_weight_pct", ascending=False)