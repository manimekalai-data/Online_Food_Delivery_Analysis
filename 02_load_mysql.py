from pathlib import Path
import os
import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "outputs" / "Final_Cleaned_Online_Food_Delivery.csv"
if not CSV_PATH.exists():
    raise FileNotFoundError("Run 01_prepare_data.py first.")

# Set these environment variables before running, or replace the defaults.
DB_USER = os.getenv("FOOD_DB_USER", "root")
DB_PASSWORD = os.getenv("FOOD_DB_PASSWORD", "YOUR_MYSQL_PASSWORD")
DB_HOST = os.getenv("FOOD_DB_HOST", "localhost")
DB_PORT = os.getenv("FOOD_DB_PORT", "3306")
DB_NAME = "online_food_delivery_db"

if DB_PASSWORD == "YOUR_MYSQL_PASSWORD":
    raise ValueError("Set FOOD_DB_PASSWORD to your MySQL password before running this file.")

# Create the database once in MySQL Workbench:
# CREATE DATABASE online_food_delivery_db;
url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(url)

df = pd.read_csv(CSV_PATH)
df.to_sql("food_orders", con=engine, if_exists="replace", index=False, chunksize=5000)
print(f"Loaded {len(df):,} rows into {DB_NAME}.food_orders")
