import os
import pandas as pd
import yfinance as yf

from Config import LOCAL_UNIVERSE_PATH, USE_DATA_CACHE, CACHE_PATH


def clean_ticker(ticker):
    ticker = str(ticker).strip().upper()

    if ticker in ["", "-", "TICKER", "NAN", "NONE"]:
        return None

    return ticker.replace(".", "-")


def get_universe():
    universe_df = pd.read_csv(LOCAL_UNIVERSE_PATH)

    tickers = []

    for ticker in universe_df["ticker"].dropna().tolist():
        cleaned = clean_ticker(ticker)
        if cleaned:
            tickers.append(cleaned)

    tickers = sorted(list(set(tickers)))

    print(f"Loaded {len(tickers)} cleaned tickers from local universe file.")
    return tickers


def load_cached_data():
    if USE_DATA_CACHE and os.path.exists(CACHE_PATH):
        print("Loading stock data from cache...")
        cache = pd.read_csv(CACHE_PATH)
        cache["ticker"] = cache["ticker"].astype(str).str.strip().str.upper()
        cache["ticker"] = cache["ticker"].apply(clean_ticker)
        cache = cache.dropna(subset=["ticker"])
        cache = cache.drop_duplicates(subset=["ticker"], keep="last")
        return cache

    print("No cache file found.")
    return pd.DataFrame()


def save_cached_data(df):
    if USE_DATA_CACHE:
        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)

        df = df.copy()
        df["ticker"] = df["ticker"].astype(str).str.strip().str.upper()
        df["ticker"] = df["ticker"].apply(clean_ticker)
        df = df.dropna(subset=["ticker"])
        df = df.drop_duplicates(subset=["ticker"], keep="last")

        df.to_csv(CACHE_PATH, index=False)
        print(f"Saved {len(df)} rows to cache: {CACHE_PATH}")


def fetch_stock_data(tickers):
    rows = []

    for i, ticker in enumerate(tickers, start=1):
        print(f"Downloading missing {i}/{len(tickers)}: {ticker}...")

        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            price = info.get("currentPrice") or info.get("regularMarketPrice")

            if price is None:
                print(f"Skipping {ticker}: no price found.")
                continue

            rows.append({
                "ticker": ticker,
                "price": price,
                "market_cap": info.get("marketCap"),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "profit_margin": info.get("profitMargins"),
                "operating_margin": info.get("operatingMargins"),
                "return_on_equity": info.get("returnOnEquity"),
                "revenue_growth": info.get("revenueGrowth"),
                "debt_to_equity": info.get("debtToEquity"),
                "free_cashflow": info.get("freeCashflow"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            })

        except Exception as e:
            print(f"Error loading {ticker}: {e}")

    return pd.DataFrame(rows)


def get_stock_data(tickers, force_refresh=False):
    tickers = [clean_ticker(t) for t in tickers]
    tickers = [t for t in tickers if t is not None]
    tickers = sorted(list(set(tickers)))

    if force_refresh or not USE_DATA_CACHE:
        print("Force refresh enabled. Downloading all tickers...")
        df = fetch_stock_data(tickers)
        save_cached_data(df)
        return df

    cached = load_cached_data()

    if cached.empty:
        print("Cache empty. Downloading all tickers...")
        df = fetch_stock_data(tickers)
        save_cached_data(df)
        return df

    cached_tickers = set(cached["ticker"].dropna().tolist())
    requested_tickers = set(tickers)

    missing_tickers = sorted(list(requested_tickers - cached_tickers))

    print(f"Requested tickers: {len(requested_tickers)}")
    print(f"Cached tickers: {len(cached_tickers)}")
    print(f"Missing tickers: {len(missing_tickers)}")

    if missing_tickers:
        print("First 20 missing tickers:")
        print(missing_tickers[:20])

        new_data = fetch_stock_data(missing_tickers)

        combined = pd.concat([cached, new_data], ignore_index=True)
        combined = combined.drop_duplicates(subset=["ticker"], keep="last")

        save_cached_data(combined)

        return combined[combined["ticker"].isin(tickers)].copy()

    print("Using complete cached stock data.")
    return cached[cached["ticker"].isin(tickers)].copy()