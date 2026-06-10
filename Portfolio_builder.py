import pandas as pd

from Config import (
    TOP_N,
    MAX_POSITION_WEIGHT_PCT,
    MAX_SECTOR_WEIGHT_PCT
)


def build_target_portfolio(scored_stocks, portfolio_value):
    selected_rows = []

    max_position_value = portfolio_value * (MAX_POSITION_WEIGHT_PCT / 100)
    max_sector_value = portfolio_value * (MAX_SECTOR_WEIGHT_PCT / 100)

    sector_allocations = {}

    ranked = scored_stocks.sort_values("total_score", ascending=False).copy()

    for _, row in ranked.iterrows():
        if len(selected_rows) >= TOP_N:
            break

        price = row["price"]
        sector = row.get("sector", "Unknown")

        if price is None or price <= 0:
            continue

        current_sector_value = sector_allocations.get(sector, 0)

        if current_sector_value + max_position_value > max_sector_value:
            continue

        target_value = max_position_value
        target_shares = int(target_value // price)

        if target_shares <= 0:
            continue

        actual_target_value = target_shares * price

        new_row = row.copy()
        new_row["target_value"] = target_value
        new_row["target_shares"] = target_shares
        new_row["actual_target_value"] = actual_target_value
        new_row["target_weight_pct"] = (
            actual_target_value / portfolio_value
        ) * 100

        selected_rows.append(new_row)

        sector_allocations[sector] = (
            current_sector_value + actual_target_value
        )

    return pd.DataFrame(selected_rows)