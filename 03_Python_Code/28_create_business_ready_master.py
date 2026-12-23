
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_geographic_prepared.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "business_ready_master_validation_report.txt"
)

df = pd.read_csv(input_file)

# Validate required columns
required_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
    "Line_Amount",
    "Transaction_Value_Status",
    "Transaction_Year",
    "Transaction_Month",
    "Transaction_Quarter",
    "Transaction_Year_Month",
    "Customer_ID_Status",
    "Product_Code",
    "Product_Description_Status",
    "Country_Original"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

print("\nBUSINESS-READY MASTER DATASET")
print("=============================")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nMissing required columns:")
print(missing_columns)

print("\nMissing values in key fields:")
key_columns = [
    "InvoiceDate",
    "Quantity",
    "Price",
    "Line_Amount",
    "Country"
]

print(df[key_columns].isna().sum())

print("\nTransaction classification:")
print(df["Transaction_Value_Status"].value_counts())

# Save final master dataset
df.to_csv(output_file, index=False)

report = f"""
BUSINESS-READY MASTER DATASET VALIDATION
========================================

Total records: {len(df)}
Total columns: {len(df.columns)}

Missing required columns:
{missing_columns}

Missing values in key fields:
{df[key_columns].isna().sum().to_string()}

Transaction classification:
{df["Transaction_Value_Status"].value_counts().to_string()}

Total line amount:
{df["Line_Amount"].sum():.2f}

No records were deleted in this preparation step.
"""

report_file.write_text(report, encoding="utf-8")

print("\nMaster dataset saved:", output_file)
print("Validation report saved:", report_file)
print("\nBUSINESS-READY MASTER DATASET CREATED!")