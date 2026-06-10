import os
import pandas as pd
from Config import CACHE_PATH

print("Cache path:", CACHE_PATH)
print("Cache exists:", os.path.exists(CACHE_PATH))

if os.path.exists(CACHE_PATH):
    df = pd.read_csv(CACHE_PATH)
    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())
    print(df.head())