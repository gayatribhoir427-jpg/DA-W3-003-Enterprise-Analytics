
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_price_classified.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_quantity_classified.csv"
)

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_classification_audit.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_classification_report.txt"
)

df = pd.read_csv(input_file)

# Default classification
df["Quantity_Quality_Status"] = "Non_Negative_Quantity"

# Negative quantity with C-prefixed invoice
c_condition = (
    (df["Quantity"] < 0) &
    (df["Invoice"].astype(str).str.startswith("C"))
)

df.loc[
    c_condition,
    "Quantity_Quality_Status"
] = "C_Prefixed_Negative_Quantity"

# Negative quantity with other invoice and zero price
other_condition = (
    (df["Quantity"] < 0) &
    (~df["Invoice"].astype(str).str.startswith("C")) &
    (df["Price"] == 0)
)

df.loc[
    other_condition,
    "Quantity_Quality_Status"
] = "Other_Invoice_Zero_Price_Negative_Quantity"

# Summary
summary = df["Quantity_Quality_Status"].value_counts()

print("\nNEGATIVE-QUANTITY CLASSIFICATION")
print("================================")
print(summary)

print("\nTotal records:", len(df))
print("Negative quantity records:", (df["Quantity"] < 0).sum())

# Create audit file containing negative quantity records
audit = df[df["Quantity"] < 0].copy()
audit.to_csv(audit_file, index=False)

# Save classified master dataset
df.to_csv(output_file, index=False)

# Save report
report = f"""
NEGATIVE-QUANTITY CLASSIFICATION REPORT
=======================================

Total records: {len(df)}

Classification summary:
{summary.to_string()}

Negative quantity records: {(df["Quantity"] < 0).sum()}

C-prefixed negative quantity records: {c_condition.sum()}

Other-invoice zero-price negative quantity records:
{other_condition.sum()}

Business interpretation:
- C-prefixed negative quantities are cancellation indicators.
- Other-invoice zero-price negative quantities are kept separate
  as other operational or adjustment records.
- These classifications do not independently confirm the
  underlying business reason.
- No records were deleted.
"""

report_file.write_text(report, encoding="utf-8")

print("\nClassified dataset saved:", output_file)
print("Audit file saved:", audit_file)
print("Report saved:", report_file)
print("\nCLASSIFICATION COMPLETED!")