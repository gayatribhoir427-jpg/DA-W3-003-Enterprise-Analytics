
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

print("\nCUSTOMER ANALYSIS - DATA INSPECTION")
print("=" * 55)

# Load dataset
df = pd.read_csv(DATA_FILE, low_memory=False)

print("\n1. DATASET OVERVIEW")
print("-" * 55)
print(f"Total records: {len(df):,}")
print(f"Total columns: {len(df.columns)}")

print("\n2. AVAILABLE COLUMNS")
print("-" * 55)

for column in df.columns:
    print(column)

# Identify customer ID column
customer_candidates = [
    "Customer_ID",
    "Customer ID",
    "CustomerID"
]

customer_col = next(
    (col for col in customer_candidates if col in df.columns),
    None
)

if customer_col is None:
    raise ValueError(
        "Customer ID column not found. "
        "Check the available columns above."
    )

print("\n3. CUSTOMER ID QUALITY")
print("-" * 55)

missing_customers = df[customer_col].isna().sum()
known_customers = df[customer_col].nunique()

print(f"Customer ID column: {customer_col}")
print(f"Missing Customer IDs: {missing_customers:,}")
print(f"Known unique customers: {known_customers:,}")
print(
    f"Customer ID completeness: "
    f"{(1 - missing_customers / len(df)) * 100:.2f}%"
)

print("\n4. CUSTOMER-RELATED COLUMNS")
print("-" * 55)

customer_related = [
    col for col in df.columns
    if "customer" in col.lower()
]

for col in customer_related:
    print(f"\nColumn: {col}")
    print(f"Missing values: {df[col].isna().sum():,}")
    print(f"Unique values: {df[col].nunique():,}")

    if df[col].nunique() <= 10:
        print("Value distribution:")
        print(df[col].value_counts(dropna=False))

print("\n5. SAMPLE CUSTOMER RECORDS")
print("-" * 55)

print(df.loc[df[customer_col].notna()].head(10).to_string(index=False))

print("\nCUSTOMER DATA INSPECTION COMPLETED")