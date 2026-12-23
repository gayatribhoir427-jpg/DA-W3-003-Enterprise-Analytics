
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_invoice_classified.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_zero_price_classified.csv"
)

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "zero_price_classification_audit.csv"
)

print("Loading dataset...")

df = pd.read_csv(input_file)

df["Zero_Price_Status"] = "Non_Zero_Price"

zero_mask = df["Price"] == 0

df.loc[zero_mask, "Zero_Price_Status"] = "Zero_Price_Other"

description = (
    df["Description"]
    .fillna("")
    .str.lower()
    .str.strip()
)

# Classify operational or unusual descriptions
operational_keywords = [
    "check", "damaged", "damage", "adjustment",
    "missing", "found", "smashed", "thrown away",
    "dotcom", "sold as set"
]

operational_mask = (
    zero_mask &
    description.str.contains(
        "|".join(operational_keywords),
        regex=True
    )
)

df.loc[
    operational_mask,
    "Zero_Price_Status"
] = "Zero_Price_Operational_or_Adjustment"

# Classify records without descriptions
missing_description_mask = zero_mask & df["Description"].isna()

df.loc[
    missing_description_mask,
    "Zero_Price_Status"
] = "Zero_Price_Missing_Description"

df.to_csv(output_file, index=False)

df.loc[zero_mask].to_csv(audit_file, index=False)

print("\nZERO-PRICE CLASSIFICATION RESULTS")
print("=================================")

print(df["Zero_Price_Status"].value_counts())

print(f"\nTotal records: {len(df)}")
print(f"Zero-price records: {zero_mask.sum()}")

print(f"\nClassified dataset saved: {output_file}")
print(f"Audit file saved: {audit_file}")

print("\nCLASSIFICATION COMPLETED!")