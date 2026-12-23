
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_transaction_amount.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_revenue_classified.csv"
)

audit_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "transaction_value_classification_audit.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "transaction_value_classification_report.txt"
)

df = pd.read_csv(input_file)

# Default classification
df["Transaction_Value_Status"] = "Unclassified"

# Positive transaction values
df.loc[
    df["Line_Amount"] > 0,
    "Transaction_Value_Status"
] = "Standard_Positive_Value"

# Negative values from C-prefixed invoices
df.loc[
    (df["Line_Amount"] < 0) &
    (df["Quantity_Quality_Status"] == "C_Prefixed_Negative_Quantity"),
    "Transaction_Value_Status"
] = "Cancellation_Indicator_Negative_Value"

# Negative values from bad-debt adjustments
df.loc[
    df["Price_Quality_Status"] == "Bad_Debt_Adjustment",
    "Transaction_Value_Status"
] = "Bad_Debt_Adjustment_Negative_Value"

# Zero transaction values
df.loc[
    df["Line_Amount"] == 0,
    "Transaction_Value_Status"
] = "Zero_Value_Transaction"

# Summary
summary = df["Transaction_Value_Status"].value_counts()

print("\nTRANSACTION VALUE CLASSIFICATION")
print("================================")

print(summary)

print("\nTotal records:", len(df))
print("Unclassified records:",
      (df["Transaction_Value_Status"] == "Unclassified").sum())

print("\nTotal line amount:",
      round(df["Line_Amount"].sum(), 2))

# Save classified dataset
df.to_csv(output_file, index=False)

# Save audit of non-standard transactions
audit = df[
    df["Transaction_Value_Status"] != "Standard_Positive_Value"
].copy()

audit.to_csv(audit_file, index=False)

# Save report
report = f"""
TRANSACTION VALUE CLASSIFICATION REPORT
=======================================

Total records: {len(df)}

Classification summary:
{summary.to_string()}

Unclassified records:
{(df["Transaction_Value_Status"] == "Unclassified").sum()}

Total line amount:
{df["Line_Amount"].sum():.2f}

No records were deleted.
Negative and zero values were retained.
"""

report_file.write_text(report, encoding="utf-8")

print("\nClassified dataset:", output_file)
print("Audit file:", audit_file)
print("Report:", report_file)
print("\nCLASSIFICATION COMPLETED!")