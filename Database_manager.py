import os
import sqlite3
import pandas as pd

DB_PATH = "Database/fundamental_engine.db"


def get_connection():
    os.makedirs("Database", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS holdings (
            ticker TEXT PRIMARY KEY,
            shares INTEGER,
            avg_cost REAL,
            last_price REAL,
            market_value REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cash_balance (
            id INTEGER PRIMARY KEY,
            cash REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portfolio_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            portfolio_value REAL,
            invested_value REAL,
            cash REAL,
            total_return_dollars REAL,
            total_return_pct REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ticker TEXT,
            action TEXT,
            current_shares INTEGER,
            target_shares INTEGER,
            trade_shares INTEGER,
            price REAL,
            estimated_trade_value REAL,
            reason TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trade_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id TEXT,
            timestamp TEXT,
            rebalance_cycle TEXT,
            ticker TEXT,
            action TEXT,
            current_shares INTEGER,
            target_shares INTEGER,
            trade_shares INTEGER,
            price REAL,
            estimated_trade_value REAL,
            estimated_slippage REAL,
            estimated_commission REAL,
            estimated_total_trade_cost REAL,
            drift_pct REAL,
            reason TEXT,
            safety_status TEXT,
            safety_note TEXT,
            execution_mode TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS benchmark_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            portfolio_value REAL,
            spy_value REAL,
            engine_return_pct REAL,
            spy_return_pct REAL,
            alpha_pct REAL,
            spy_current_price REAL
        )
    """)

    conn.commit()
    conn.close()


def save_dataframe(table_name, df, if_exists="replace"):

    if df is None:
        print(f"Skipping {table_name}: dataframe is None")
        return

    if df.empty:
        print(f"Skipping {table_name}: dataframe is empty")
        return

    if len(df.columns) == 0:
        print(f"Skipping {table_name}: no columns")
        return

    conn = get_connection()

    df.to_sql(
        table_name,
        conn,
        if_exists=if_exists,
        index=False
    )

    conn.close()


def append_dataframe(table_name, df):
    conn = get_connection()
    df.to_sql(table_name, conn, if_exists="append", index=False)
    conn.close()


def load_table(table_name):
    conn = get_connection()
    try:
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df