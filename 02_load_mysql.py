
from pathlib import Path
import os
import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent

CSV_PATH = ROOT / "01_Prepared_Data" / "Final_Cleaned_Online_Food_Delivery_Fixed.csv"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"Cleaned CSV file not found: {CSV_PATH}")

# MySQL connection details
DB_USER = os.getenv("FOOD_DB_USER", "root")
DB_PASSWORD = os.getenv("FOOD_DB_PASSWORD", "YOUR_MYSQL_PASSWORD")
DB_HOST = os.getenv("FOOD_DB_HOST", "localhost")
DB_PORT = os.getenv("FOOD_DB_PORT", "3306")

# Use your existing Project 2 database name
DB_NAME = "online_food_delivery_db"

if DB_PASSWORD == "YOUR_MYSQL_PASSWORD":
    raise ValueError("Set your MySQL password before running this file.")

url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(url)

df = pd.read_csv(CSV_PATH)

df.to_sql(
    "food_delivery",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=5000
)

print(f"Loaded {len(df):,} rows into {DB_NAME}.food_delivery")
