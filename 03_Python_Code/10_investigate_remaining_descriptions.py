
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = base / "02_Cleaned_Datasets" / "online_retail_II_description_recovered.csv"
output_file = base / "06_Exploratory_Data_Analysis" / "02_Data_Cleaning" / "remaining_missing_descriptions.csv"

print("Loading recovered dataset...")

df = pd.read_csv(input_file)

missing = df[df["Description"].isna()].copy()

print("\nREMAINING MISSING DESCRIPTION ANALYSIS")
print("=====================================")

print(f"Total dataset rows: {len(df)}")
print(f"Remaining missing descriptions: {len(missing)}")

print("\nMissing descriptions by StockCode:")
print(missing["StockCode"].value_counts().head(30))

print("\nSample of 20 remaining records:")
print(missing[[
    "Invoice", "StockCode", "Quantity",
    "InvoiceDate", "Price", "Customer ID", "Country"
]].head(20).to_string(index=False))

missing.to_csv(output_file, index=False)

print(f"\nInvestigation file saved: {output_file}")
print("\nINVESTIGATION COMPLETED!")