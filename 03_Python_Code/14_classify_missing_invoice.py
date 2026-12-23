
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = base / "02_Cleaned_Datasets" / "online_retail_II_classified.csv"

output_file = base / "02_Cleaned_Datasets" / "online_retail_II_invoice_classified.csv"

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "missing_invoice_classification.csv"
)

print("Loading classified dataset...")

df = pd.read_csv(input_file)

df["Invoice_Quality_Status"] = "Available"

missing_invoice_mask = df["Invoice"].isna()

df.loc[
    missing_invoice_mask,
    "Invoice_Quality_Status"
] = "Missing_Invoice"

# Save all records
df.to_csv(output_file, index=False)

# Save missing invoice records separately
df.loc[missing_invoice_mask].to_csv(audit_file, index=False)

print("\nINVOICE CLASSIFICATION RESULTS")
print("==============================")

print(df["Invoice_Quality_Status"].value_counts())

print(f"\nTotal records: {len(df)}")
print(f"Missing invoices: {missing_invoice_mask.sum()}")

print(f"\nClassified dataset saved: {output_file}")
print(f"Audit file saved: {audit_file}")

print("\nINVOICE CLASSIFICATION COMPLETED!")