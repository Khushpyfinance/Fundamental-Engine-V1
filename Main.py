import os

from Config import STARTING_CASH, FORCE_REBALANCE_ON_RISK_BREACH
from Data_loader import get_stock_data, get_universe
from Scorer import score_stocks
from Portfolio_builder import build_target_portfolio
from Order_generator import generate_orders
from Portfolio_state import (
    load_current_holdings,
    update_holdings_from_orders,
    load_cash_balance
)
from Portfolio_valuation import value_portfolio
from Performance_tracker import record_portfolio_history
from Performance_engine import calculate_performance_metrics
from Benchmark_engine import record_benchmark_performance
from Portfolio_analytics import calculate_portfolio_analytics
from Sector_analytics import calculate_sector_analytics, calculate_industry_analytics
from Portfolio_summary import create_portfolio_summary
from Rebalance_scheduler import is_rebalance_due, save_rebalance_date
from Rebalance_report import create_rebalance_report
from Target_portfolio_checks import (
    check_target_sector_limits,
    check_target_position_limits
)
from Safety_controls import (
    enforce_live_trading_lock,
    apply_order_safety_controls,
    filter_executable_safe_orders,
    check_sector_limits,
    check_position_limits
)
from Trade_analysis import calculate_trade_analysis
from Trade_logger import log_executed_trades
from Manual_executor import ManualExecutor
from Database_manager import initialize_database, save_dataframe
from Config import EXECUTION_MODE, SUBMIT_ORDERS_TO_ALPACA
from Alpaca_executor import AlpacaPaperExecutor
from Portfolio_sync import (
    get_alpaca_positions_df,
    reconcile_engine_vs_alpaca,
    block_invalid_alpaca_sells
)
from Config import TEST_ALPACA_ORDER, TEST_ALPACA_SYMBOL, TEST_ALPACA_QTY
from Config import USE_ALPACA_AS_SOURCE_OF_TRUTH
from Portfolio_sync import convert_alpaca_positions_to_engine_holdings

os.makedirs("Outputs", exist_ok=True)


def main():
    print("Starting Fundamental Engine v1...")

    initialize_database()
    enforce_live_trading_lock()

    print("\nLoading universe...")
    universe = get_universe()

    print("\nLoading market and fundamental data...")
    raw_data = get_stock_data(universe)
    raw_data.to_csv("Outputs/raw_data.csv", index=False)
    save_dataframe("raw_data", raw_data)

    print("\nScoring stocks...")
    scored = score_stocks(raw_data)
    scored.to_csv("Outputs/scored_stocks.csv", index=False)
    save_dataframe("scored_stocks", scored)

    print("\nLoading current portfolio state...")

    alpaca_positions = None
    executor = None

    if EXECUTION_MODE == "ALPACA_PAPER" and USE_ALPACA_AS_SOURCE_OF_TRUTH:
        print("\nConnecting to Alpaca before portfolio calculations...")

        executor = AlpacaPaperExecutor()
        account = executor.check_account()

        print("\nPulling Alpaca positions...")
        alpaca_positions = get_alpaca_positions_df(executor)

        alpaca_positions.to_csv(
            "Outputs/alpaca_positions.csv",
            index=False
        )

        save_dataframe(
            "alpaca_positions",
            alpaca_positions
        )

        current_holdings = convert_alpaca_positions_to_engine_holdings(
            alpaca_positions
        )

        current_cash = float(account.cash)
        broker_portfolio_value = float(account.portfolio_value)

        print("\nUsing Alpaca as portfolio source of truth.")
        print("\nSynced Engine Holdings From Alpaca:")
        print(current_holdings)
        print(f"Synced Cash From Alpaca: ${current_cash:,.2f}")

    else:
        current_holdings = load_current_holdings()
        current_cash = load_cash_balance(STARTING_CASH)
        broker_portfolio_value = None
        print(f"Current cash balance: ${current_cash:,.2f}")

    print("\nValuing current portfolio...")
    valued_holdings, invested_value, portfolio_value = value_portfolio(
    current_holdings=current_holdings,
    raw_data=raw_data,
    cash=current_cash,
    broker_portfolio_value=broker_portfolio_value
)

    valued_holdings.to_csv("Outputs/valued_holdings.csv", index=False)
    save_dataframe("valued_holdings", valued_holdings)

    print(f"Invested Value: ${invested_value:,.2f}")
    print(f"Total Portfolio Value: ${portfolio_value:,.2f}")

    print("\nRecording portfolio history...")
    portfolio_history = record_portfolio_history(
        portfolio_value=portfolio_value,
        invested_value=invested_value,
        cash=current_cash,
        starting_cash=STARTING_CASH
    )

    portfolio_history.to_csv("Outputs/portfolio_history.csv", index=False)
    save_dataframe("portfolio_history", portfolio_history)

    print("\nRecording benchmark performance vs SPY...")
    benchmark_history = record_benchmark_performance(
        portfolio_value=portfolio_value,
        starting_cash=STARTING_CASH
    )

    benchmark_history.to_csv("Outputs/benchmark_history.csv", index=False)
    save_dataframe("benchmark_history", benchmark_history)

    print("\nLatest Benchmark Entry:")
    print(benchmark_history.tail(1))

    print("\nLatest Portfolio History Entry:")
    print(portfolio_history.tail(1))

    print("\nCalculating performance metrics...")
    performance_metrics = calculate_performance_metrics(
        portfolio_history=portfolio_history,
        benchmark_history=benchmark_history
    )

    performance_metrics.to_csv("Outputs/performance_metrics.csv", index=False)
    save_dataframe("performance_metrics", performance_metrics)

    print("\nPerformance Metrics:")
    print(performance_metrics)

    print("\nBuilding target portfolio...")
    target_portfolio = build_target_portfolio(scored, portfolio_value)
    target_portfolio.to_csv("Outputs/target_portfolio.csv", index=False)
    save_dataframe("target_portfolio", target_portfolio)

    print("\nChecking target portfolio limits...")
    target_sector_checks = check_target_sector_limits(target_portfolio)
    target_position_checks = check_target_position_limits(target_portfolio)

    target_sector_checks.to_csv(
        "Outputs/target_sector_limit_checks.csv",
        index=False
    )

    target_position_checks.to_csv(
        "Outputs/target_position_limit_checks.csv",
        index=False
    )

    save_dataframe("target_sector_limit_checks", target_sector_checks)
    save_dataframe("target_position_limit_checks", target_position_checks)

    print("\nTarget Sector Limit Checks:")
    print(target_sector_checks)

    print("\nTarget Position Limit Checks:")
    print(target_position_checks)

    empty_orders_for_analytics = target_portfolio.copy()
    empty_orders_for_analytics["action"] = "HOLD"
    empty_orders_for_analytics["estimated_trade_value"] = 0

    portfolio_analytics = calculate_portfolio_analytics(
        valued_holdings=valued_holdings,
        cash=current_cash,
        portfolio_value=portfolio_value,
        orders_df=empty_orders_for_analytics
    )

    portfolio_analytics.to_csv("Outputs/portfolio_analytics.csv", index=False)
    save_dataframe("portfolio_analytics", portfolio_analytics)

    print("\nPortfolio Analytics:")
    print(portfolio_analytics)

    print("\nCalculating sector analytics...")
    sector_analytics = calculate_sector_analytics(
        valued_holdings=valued_holdings,
        raw_data=raw_data
    )

    industry_analytics = calculate_industry_analytics(
        valued_holdings=valued_holdings,
        raw_data=raw_data
    )

    sector_analytics.to_csv("Outputs/sector_analytics.csv", index=False)
    industry_analytics.to_csv("Outputs/industry_analytics.csv", index=False)

    save_dataframe("sector_analytics", sector_analytics)
    save_dataframe("industry_analytics", industry_analytics)

    print("\nSector Analytics:")
    print(sector_analytics)

    print("\nChecking portfolio risk limits...")
    sector_limit_checks = check_sector_limits(sector_analytics)
    position_limit_checks = check_position_limits(valued_holdings)

    sector_limit_checks.to_csv("Outputs/sector_limit_checks.csv", index=False)
    position_limit_checks.to_csv("Outputs/position_limit_checks.csv", index=False)

    save_dataframe("sector_limit_checks", sector_limit_checks)
    save_dataframe("position_limit_checks", position_limit_checks)

    print("\nSector Limit Checks:")
    print(sector_limit_checks)

    risk_breach_exists = (
        not sector_limit_checks.empty
        and (sector_limit_checks["status"] == "BREACH").any()
    )

    print("\nCreating portfolio summary...")
    portfolio_summary = create_portfolio_summary(
        portfolio_value=portfolio_value,
        invested_value=invested_value,
        cash=current_cash,
        valued_holdings=valued_holdings,
        sector_analytics=sector_analytics,
        performance_metrics=performance_metrics,
        benchmark_history=benchmark_history
    )

    portfolio_summary.to_csv("Outputs/portfolio_summary.csv", index=False)
    save_dataframe("portfolio_summary", portfolio_summary)

    print("\nPortfolio Summary:")
    print(portfolio_summary)

    print("\nPosition Limit Checks:")
    print(position_limit_checks)

    print("\nIndustry Analytics:")
    print(industry_analytics.head(20))

    print("\nTop Ranked Stocks:")
    print(scored[["ticker", "price", "total_score"]].head(20))

    print("\nTarget Portfolio:")
    print(target_portfolio)

    print("\nChecking rebalance schedule...")
    rebalance_due, rebalance_reason = is_rebalance_due()

    if risk_breach_exists and FORCE_REBALANCE_ON_RISK_BREACH:
        rebalance_due = True
        rebalance_reason = "Forced rebalance due to portfolio risk breach."

    print(f"Rebalance Due: {rebalance_due}")
    print(f"Reason: {rebalance_reason}")

    if rebalance_due:
        print("\nGenerating rebalance orders...")
        orders_df = generate_orders(target_portfolio, current_holdings)
        save_rebalance_date()
    else:
        print("\nRebalance not due. Creating HOLD orders only.")
        orders_df = generate_orders(target_portfolio, current_holdings)
        orders_df["action"] = "HOLD"
        orders_df["trade_shares"] = 0
        orders_df["estimated_trade_value"] = 0
        orders_df["estimated_slippage"] = 0
        orders_df["estimated_commission"] = 0
        orders_df["estimated_total_trade_cost"] = 0

    print("\nApplying order safety controls...")
    orders_df = apply_order_safety_controls(orders_df)

    orders_df.to_csv("Outputs/order_list.csv", index=False)
    save_dataframe("orders", orders_df)

    print("\nCreating rebalance report...")
    rebalance_report = create_rebalance_report(
        current_holdings=current_holdings,
        target_portfolio=target_portfolio,
        portfolio_value=portfolio_value
    )

    rebalance_report.to_csv("Outputs/rebalance_report.csv", index=False)
    save_dataframe("rebalance_report", rebalance_report)

    print("\nRebalance Report:")
    print(rebalance_report)

    print("\nCalculating trade analysis...")
    trade_analysis = calculate_trade_analysis(
        orders_df=orders_df,
        portfolio_value=portfolio_value
    )

    trade_analysis.to_csv("Outputs/trade_analysis.csv", index=False)
    save_dataframe("trade_analysis", trade_analysis)

    print("\nTrade Analysis:")
    print(trade_analysis)

    print("\nPreviewing orders through execution interface...")

    if EXECUTION_MODE == "ALPACA_PAPER":
            if executor is None:
                executor = AlpacaPaperExecutor()
                executor.check_account()

                print("\nPulling Alpaca positions for sync check...")
                alpaca_positions = get_alpaca_positions_df(executor)

            alpaca_positions.to_csv(
                "Outputs/alpaca_positions.csv",
                index=False
            )

            save_dataframe(
                "alpaca_positions",
                alpaca_positions
            )

            print("\nReconciling engine holdings vs Alpaca positions...")
            sync_report = reconcile_engine_vs_alpaca(
                engine_holdings=current_holdings,
                alpaca_positions=alpaca_positions
            )

            sync_report.to_csv(
                "Outputs/alpaca_sync_report.csv",
                index=False
            )

            save_dataframe(
                "alpaca_sync_report",
                sync_report
            )

            print("\nAlpaca Sync Report:")
            print(sync_report)

            print("\nApplying Alpaca-specific execution safety checks...")
            orders_df = block_invalid_alpaca_sells(
                orders_df=orders_df,
                alpaca_positions=alpaca_positions
            )

            orders_df.to_csv("Outputs/order_list.csv", index=False)
            save_dataframe("orders", orders_df)

            alpaca_submitted_orders = executor.submit_orders(
                orders_df,
                actually_submit=SUBMIT_ORDERS_TO_ALPACA
            )

            if not alpaca_submitted_orders.empty:
                save_dataframe(
                    "alpaca_submitted_orders",
                    alpaca_submitted_orders
                )
            else:
                print("No Alpaca orders to save.")

            executor.get_positions()

    else:
        executor = ManualExecutor()
        executor.preview_orders(orders_df)

    executable_orders = filter_executable_safe_orders(orders_df)

    print("\nExecutable Orders:")
    print(executable_orders)

    print("\nLogging executed trades...")
    log_executed_trades(orders_df)

    if EXECUTION_MODE == "ALPACA_PAPER" and USE_ALPACA_AS_SOURCE_OF_TRUTH:
        print("\nSkipping internal holdings update because Alpaca is source of truth.")

        updated_alpaca_positions = get_alpaca_positions_df(executor)

        updated_holdings = convert_alpaca_positions_to_engine_holdings(
            updated_alpaca_positions
        )

        updated_account = executor.client.get_account()
        cash = float(updated_account.cash)

    else:
        print("\nUpdating current holdings based on generated paper orders...")

        updated_holdings, cash = update_holdings_from_orders(
            current_holdings=current_holdings,
            orders_df=orders_df,
            starting_cash=STARTING_CASH
        )

    updated_holdings.to_csv("Outputs/updated_holdings.csv", index=False)
    save_dataframe("holdings", updated_holdings)

    print("\nUpdated Holdings:")
    print(updated_holdings)

    print(f"\nCash Balance: ${cash:,.2f}")

    print("\nFundamental Engine v1 run complete.")
    print("Check the Outputs folder and Database/fundamental_engine.db.")


if __name__ == "__main__":
    main()