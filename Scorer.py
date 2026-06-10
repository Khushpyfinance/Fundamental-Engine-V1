import numpy as np


def percentile_score(series, higher_is_better=True):
    scores = series.rank(pct=True) * 100

    if not higher_is_better:
        scores = 100 - scores

    return scores


def score_stocks(df):
    df = df.copy()

    df = df.dropna(subset=["price", "market_cap"])

    df["quality_score"] = (
        percentile_score(df["profit_margin"].fillna(0), True) * 0.35 +
        percentile_score(df["operating_margin"].fillna(0), True) * 0.35 +
        percentile_score(df["return_on_equity"].fillna(0), True) * 0.30
    )

    df["valuation_score"] = (
        percentile_score(df["pe_ratio"].replace([np.inf, -np.inf], np.nan).fillna(999), False) * 0.50 +
        percentile_score(df["forward_pe"].replace([np.inf, -np.inf], np.nan).fillna(999), False) * 0.50
    )

    df["growth_score"] = percentile_score(df["revenue_growth"].fillna(0), True)

    df["risk_score"] = percentile_score(df["debt_to_equity"].fillna(999), False)

    df["momentum_score"] = 100 - (
        ((df["fifty_two_week_high"] - df["price"]) / df["fifty_two_week_high"])
        .replace([np.inf, -np.inf], np.nan)
        .fillna(1)
        * 100
    )

    df["total_score"] = (
        df["quality_score"] * 0.35 +
        df["valuation_score"] * 0.25 +
        df["growth_score"] * 0.20 +
        df["momentum_score"] * 0.10 +
        df["risk_score"] * 0.10
    )

    return df.sort_values("total_score", ascending=False)