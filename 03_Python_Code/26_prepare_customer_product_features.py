
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_date_prepared.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_customer_product_prepared.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "customer_product_feature_report.txt"
)

df = pd.read_csv(input_file)

# Customer identification status
df["Customer_ID_Status"] = "Known_Customer"

df.loc[
    df["Customer ID"].isna(),
    "Customer_ID_Status"
] = "Missing_Customer_ID"

# Product code preparation
df["Product_Code"] = df["StockCode"].astype(str).str.strip()

# Product description status
df["Product_Description_Status"] = "Available"

df.loc[
    df["Description"].isna(),
    "Product_Description_Status"
] = "Missing_Description"

# Customer analysis eligibility
df["Customer_Analysis_Eligible"] = (
    df["Customer ID"].notna()
)

# Product analysis eligibility
df["Product_Analysis_Eligible"] = (
    df["Product_Code"].notna() &
    (df["Product_Code"] != "")
)

# Summary
print("\nCUSTOMER AND PRODUCT FEATURE PREPARATION")
print("========================================")

print("\nCustomer ID status:")
print(df["Customer_ID_Status"].value_counts())

print("\nProduct description status:")
print(df["Product_Description_Status"].value_counts())

print("\nCustomer analysis eligibility:")
print(df["Customer_Analysis_Eligible"].value_counts())

print("\nProduct analysis eligibility:")
print(df["Product_Analysis_Eligible"].value_counts())

print("\nUnique product codes:",
      df["Product_Code"].nunique())

print("\nUnique known customers:",
      df["Customer ID"].nunique())

print("\nTotal records:", len(df))

# Save dataset
df.to_csv(output_file, index=False)

report = f"""
CUSTOMER AND PRODUCT FEATURE REPORT
===================================

Total records: {len(df)}

Customer ID status:
{df["Customer_ID_Status"].value_counts().to_string()}

Product description status:
{df["Product_Description_Status"].value_counts().to_string()}

Customer analysis eligibility:
{df["Customer_Analysis_Eligible"].value_counts().to_string()}

Product analysis eligibility:
{df["Product_Analysis_Eligible"].value_counts().to_string()}

Unique product codes:
{df["Product_Code"].nunique()}

Unique known customers:
{df["Customer ID"].nunique()}
"""

report_file.write_text(report, encoding="utf-8")

print("\nPrepared dataset:", output_file)
print("Report:", report_file)
print("\nCUSTOMER AND PRODUCT PREPARATION COMPLETED!")