
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_revenue_classified.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_date_prepared.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "date_feature_validation_report.txt"
)

df = pd.read_csv(input_file)

# Convert InvoiceDate into datetime
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# Create date features
df["Transaction_Date"] = df["InvoiceDate"].dt.date

df["Transaction_Year"] = df["InvoiceDate"].dt.year

df["Transaction_Month"] = df["InvoiceDate"].dt.month_name()

df["Transaction_Month_Number"] = df["InvoiceDate"].dt.month

df["Transaction_Quarter"] = (
    "Q" + df["InvoiceDate"].dt.quarter.astype(str)
)

df["Transaction_Year_Month"] = (
    df["InvoiceDate"].dt.strftime("%Y-%m")
)

df["Transaction_Day"] = df["InvoiceDate"].dt.day

df["Transaction_Weekday"] = (
    df["InvoiceDate"].dt.day_name()
)

# Validation
print("\nDATE FEATURE PREPARATION")
print("========================")

print("Total records:", len(df))

print(
    "Missing transaction dates:",
    df["InvoiceDate"].isna().sum()
)

print(
    "Date range:",
    df["InvoiceDate"].min(),
    "to",
    df["InvoiceDate"].max()
)

print("\nYear distribution:")
print(df["Transaction_Year"].value_counts().sort_index())

print("\nQuarter distribution:")
print(df["Transaction_Quarter"].value_counts().sort_index())

print("\nSample prepared records:")
print(
    df[
        [
            "InvoiceDate",
            "Transaction_Date",
            "Transaction_Year",
            "Transaction_Month",
            "Transaction_Quarter",
            "Transaction_Year_Month",
            "Transaction_Weekday"
        ]
    ].head(10).to_string(index=False)
)

# Save dataset
df.to_csv(output_file, index=False)

report = f"""
DATE FEATURE VALIDATION REPORT
==============================

Total records: {len(df)}

Missing transaction dates:
{df["InvoiceDate"].isna().sum()}

Date range:
{df["InvoiceDate"].min()} to {df["InvoiceDate"].max()}

Year distribution:
{df["Transaction_Year"].value_counts().sort_index().to_string()}

Quarter distribution:
{df["Transaction_Quarter"].value_counts().sort_index().to_string()}

Weekday distribution:
{df["Transaction_Weekday"].value_counts().to_string()}
"""

report_file.write_text(report, encoding="utf-8")

print("\nPrepared dataset:", output_file)
print("Report:", report_file)
print("\nDATE FEATURE PREPARATION COMPLETED!")