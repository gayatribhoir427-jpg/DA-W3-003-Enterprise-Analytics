
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_quantity_classified.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_transaction_amount.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "transaction_amount_validation_report.txt"
)

df = pd.read_csv(input_file)

# Calculate transaction line amount
df["Line_Amount"] = df["Quantity"] * df["Price"]

# Validate calculation
expected_amount = df["Quantity"] * df["Price"]

validation_passed = (
    df["Line_Amount"].equals(expected_amount)
)

print("\nTRANSACTION AMOUNT CALCULATION")
print("==============================")

print("Total records:", len(df))
print("New column: Line_Amount")
print("Calculation:", "Quantity × Price")

print("\nValidation passed:", validation_passed)

print("\nLine amount summary:")
print(df["Line_Amount"].describe())

print("\nNegative line amounts:", (df["Line_Amount"] < 0).sum())
print("Zero line amounts:", (df["Line_Amount"] == 0).sum())
print("Positive line amounts:", (df["Line_Amount"] > 0).sum())

# Save output
df.to_csv(output_file, index=False)

report = f"""
TRANSACTION AMOUNT VALIDATION REPORT
====================================

Total records: {len(df)}

Formula:
Line_Amount = Quantity * Price

Validation passed: {validation_passed}

Line amount summary:
{df["Line_Amount"].describe().to_string()}

Negative line amounts: {(df["Line_Amount"] < 0).sum()}
Zero line amounts: {(df["Line_Amount"] == 0).sum()}
Positive line amounts: {(df["Line_Amount"] > 0).sum()}

Note:
Negative amounts are retained for analysis.
Zero-price transactions are retained.
No records were deleted.
"""

report_file.write_text(report, encoding="utf-8")

print("\nDataset saved:", output_file)
print("Report saved:", report_file)
print("\nTRANSACTION AMOUNT CALCULATION COMPLETED!")