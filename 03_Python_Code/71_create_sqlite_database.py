
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

DATABASE_DIR = BASE_DIR / "05_SQL_Scripts"
DATABASE_PATH = DATABASE_DIR / "enterprise_analytics.db"

print("=" * 75)
print("SQLITE DATABASE CREATION")
print("=" * 75)

# Verify source dataset
if not CSV_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Create database
connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

# Import CSV using pandas
import pandas as pd

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(CSV_PATH, low_memory=False)

print(f"Rows loaded: {len(df):,}")
print(f"Columns loaded: {len(df.columns)}")

# Import into SQLite
print("\n2. IMPORTING DATA INTO SQLITE")

df.to_sql(
    "retail_transactions",
    connection,
    if_exists="replace",
    index=False
)

# Verify imported data
print("\n3. VERIFYING DATABASE")

cursor.execute("SELECT COUNT(*) FROM retail_transactions")
row_count = cursor.fetchone()[0]

cursor.execute("PRAGMA table_info(retail_transactions)")
columns = cursor.fetchall()

print(f"Database rows: {row_count:,}")
print(f"Database columns: {len(columns)}")

# Display first five records
print("\n4. SAMPLE DATABASE RECORDS")

cursor.execute("""
    SELECT Invoice, StockCode, Description, Quantity, Price, Country
    FROM retail_transactions
    LIMIT 5
""")

for record in cursor.fetchall():
    print(record)

connection.commit()
connection.close()

print("\n5. DATABASE FILE")
print(DATABASE_PATH)
print(f"Database exists: {DATABASE_PATH.exists()}")

if row_count == len(df):
    print("\nDATABASE CREATION SUCCESSFUL")
else:
    print("\nDATABASE VALIDATION FAILED")

print("=" * 75)
