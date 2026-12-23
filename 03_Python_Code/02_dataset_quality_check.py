
from pathlib import Path
import pandas as pd

# Project location
BASE_DIR = Path(__file__).resolve().parents[1]

# Original dataset location
DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

print("=" * 60)
print("ONLINE RETAIL II - DATA QUALITY CHECK")
print("=" * 60)

# Read both worksheets
sheets = pd.read_excel(DATA_PATH, sheet_name=None)

# Combine both worksheets into one DataFrame
df = pd.concat(sheets.values(), ignore_index=True)

print("\n1. DATASET DIMENSIONS")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n2. COLUMN NAMES")
print(df.columns.tolist())

print("\n3. DATA TYPES")
print(df.dtypes)

print("\n4. MISSING VALUES")
print(df.isnull().sum())

print("\n5. DUPLICATE ROWS")
print(df.duplicated().sum())

print("\n6. FIRST FIVE RECORDS")
print(df.head())

print("\n7. NUMERICAL SUMMARY")
print(df.describe())

print("\n" + "=" * 60)
print("DATA QUALITY CHECK COMPLETED!")
print("=" * 60)