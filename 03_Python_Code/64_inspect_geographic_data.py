
import pandas as pd
from pathlib import Path

print("\n" + "=" * 75)
print("GEOGRAPHIC DATA INSPECTION")
print("=" * 75)

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("\n1. LOADING BUSINESS-READY DATASET")
df = pd.read_csv(INPUT_FILE, low_memory=False)

print(f"Dataset rows: {len(df):,}")
print(f"Dataset columns: {len(df.columns)}")

print("\n2. CHECKING GEOGRAPHIC COLUMNS")
geo_columns = [
    col for col in df.columns
    if any(word in col.lower() for word in
           ["country", "region", "city", "continent", "postal", "address"])
]

print("Geographic-related columns:")
for col in geo_columns:
    print(f"- {col}")

print("\n3. COUNTRY DATA QUALITY")
print("Missing Country records:", df["Country"].isna().sum())
print("Unique countries:", df["Country"].nunique())

print("\n4. TOP 20 COUNTRIES BY TRANSACTION RECORDS")
country_records = (
    df.groupby("Country", dropna=False)
    .size()
    .reset_index(name="Transaction_Records")
    .sort_values("Transaction_Records", ascending=False)
)

print(country_records.head(20).to_string(index=False))

print("\n5. COUNTRY-LEVEL TRANSACTION VALUE")
country_value = (
    df.groupby("Country", dropna=False)
    .agg(
        Transaction_Records=("Line_Amount", "size"),
        Total_Transaction_Value=("Line_Amount", "sum"),
        Positive_Sales=("Line_Amount", lambda x: x[x > 0].sum()),
        Negative_Value=("Line_Amount", lambda x: x[x < 0].sum()),
        Unique_Customers=("Customer ID", "nunique")
    )
    .reset_index()
    .sort_values("Positive_Sales", ascending=False)
)

print(country_value.head(20).to_string(index=False))

print("\n6. VALIDATION")
print("Total transaction records:", country_value["Transaction_Records"].sum())
print("Unique countries in summary:", country_value["Country"].nunique())
print("Master dataset records:", len(df))

print("\n7. SAVING INITIAL COUNTRY SUMMARIES")

country_records.to_csv(
    OUTPUT_DIR / "country_transaction_record_summary.csv",
    index=False
)

country_value.to_csv(
    OUTPUT_DIR / "country_transaction_value_summary.csv",
    index=False,
    float_format="%.12f"
)

print("\nSaved:")
print("- country_transaction_record_summary.csv")
print("- country_transaction_value_summary.csv")

print("\nGEOGRAPHIC DATA INSPECTION COMPLETED")
print("=" * 75)
