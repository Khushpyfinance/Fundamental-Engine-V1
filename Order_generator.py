import pandas as pd

from Config import (
    REBALANCE_THRESHOLD_PCT,
    COMMISSION_PER_TRADE,
    SIMULATED_SLIPPAGE_PCT,
    FORCE_REBALANCE
)


def generate_orders(target_portfolio, current_holdings):
    orders = []

    effective_threshold = 0 if FORCE_REBALANCE else REBALANCE_THRESHOLD_PCT

    current_map = {}

    if not current_holdings.empty:
        current_map = (
            current_holdings.set_index("ticker")["shares"]
            .to_dict()
        )

    target_map = (
        target_portfolio.set_index("ticker")["target_shares"]
        .to_dict()
    )

    price_map = (
        target_portfolio.set_index("ticker")["price"]
        .to_dict()
    )

    all_tickers = set(current_map.keys()).union(set(target_map.keys()))

    for ticker in all_tickers:
        current_shares = int(current_map.get(ticker, 0))
        target_shares = int(target_map.get(ticker, 0))
        price = float(price_map.get(ticker, 0))

        share_diff = target_shares - current_shares

        if current_shares == 0 and target_shares > 0:
            drift_pct = 100
        elif target_shares == 0 and current_shares > 0:
            drift_pct = 100
        elif target_shares == 0:
            drift_pct = 0
        else:
            drift_pct = abs(share_diff / target_shares) * 100

        if share_diff > 0 and drift_pct >= effective_threshold:
            action = "BUY"
            trade_shares = share_diff
        elif share_diff < 0 and drift_pct >= effective_threshold:
            action = "SELL"
            trade_shares = abs(share_diff)
        else:
            action = "HOLD"
            trade_shares = 0

        estimated_trade_value = trade_shares * price

        estimated_slippage = (
            estimated_trade_value * SIMULATED_SLIPPAGE_PCT
            if action in ["BUY", "SELL"]
            else 0
        )

        estimated_commission = (
            COMMISSION_PER_TRADE
            if action in ["BUY", "SELL"]
            else 0
        )

        estimated_total_trade_cost = (
            estimated_slippage + estimated_commission
        )

        orders.append({
            "ticker": ticker,
            "action": action,
            "current_shares": current_shares,
            "target_shares": target_shares,
            "trade_shares": trade_shares,
            "price": price,
            "estimated_trade_value": estimated_trade_value,
            "estimated_slippage": estimated_slippage,
            "estimated_commission": estimated_commission,
            "estimated_total_trade_cost": estimated_total_trade_cost,
            "drift_pct": drift_pct,
            "reason": "Portfolio rebalance based on Fundamental Engine v1"
        })

    return pd.DataFrame(orders)