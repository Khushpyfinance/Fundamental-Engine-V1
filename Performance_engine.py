import pandas as pd


def calculate_max_drawdown(values):
    running_max = values.cummax()
    drawdowns = (values / running_max) - 1
    return drawdowns.min() * 100


def calculate_performance_metrics(portfolio_history, benchmark_history):
    if portfolio_history.empty:
        return pd.DataFrame()

    portfolio = portfolio_history.copy()
    benchmark = benchmark_history.copy()

    portfolio["timestamp"] = pd.to_datetime(portfolio["timestamp"])
    portfolio = portfolio.sort_values("timestamp")

    portfolio["portfolio_return_pct_period"] = (
        portfolio["portfolio_value"].pct_change() * 100
    )

    latest = portfolio.iloc[-1]

    metrics = {
        "latest_timestamp": latest["timestamp"],
        "latest_portfolio_value": latest["portfolio_value"],
        "total_return_pct": latest["total_return_pct"],
        "max_drawdown_pct": calculate_max_drawdown(portfolio["portfolio_value"]),
        "periods_recorded": len(portfolio),
        "avg_period_return_pct": portfolio["portfolio_return_pct_period"].mean(),
        "volatility_pct": portfolio["portfolio_return_pct_period"].std(),
    }

    if not benchmark.empty:
        benchmark["timestamp"] = pd.to_datetime(benchmark["timestamp"])
        benchmark = benchmark.sort_values("timestamp")
        latest_benchmark = benchmark.iloc[-1]

        metrics["spy_return_pct"] = latest_benchmark["spy_return_pct"]
        metrics["alpha_pct"] = latest_benchmark["alpha_pct"]
        metrics["spy_value"] = latest_benchmark["spy_value"]

    return pd.DataFrame([metrics])