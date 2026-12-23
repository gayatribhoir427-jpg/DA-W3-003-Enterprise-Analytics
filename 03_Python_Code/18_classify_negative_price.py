
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_zero_price_classified.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_price_classified.csv"
)

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_price_classification_audit.csv"
)

print("Loading dataset...")

df = pd.read_csv(input_file)

df["Price_Quality_Status"] = "Non_Negative_Price"

negative_mask = df["Price"] < 0

bad_debt_mask = (
    negative_mask &
    df["Description"].fillna("").str.contains(
        "adjust bad debt",
        case=False,
        regex=False
    )
)

df.loc[
    negative_mask,
    "Price_Quality_Status"
] = "Negative_Price_Other"

df.loc[
    bad_debt_mask,
    "Price_Quality_Status"
] = "Bad_Debt_Adjustment"

df.to_csv(output_file, index=False)

df.loc[negative_mask].to_csv(audit_file, index=False)

print("\nNEGATIVE-PRICE CLASSIFICATION RESULTS")
print("=====================================")

print(df["Price_Quality_Status"].value_counts())

print(f"\nTotal records: {len(df)}")
print(f"Negative-price records: {negative_mask.sum()}")
print(f"Bad-debt adjustments: {bad_debt_mask.sum()}")

print(f"\nClassified dataset saved: {output_file}")
print(f"Audit file saved: {audit_file}")

print("\nCLASSIFICATION COMPLETED!")