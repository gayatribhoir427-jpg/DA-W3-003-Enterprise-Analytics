
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_customer_product_prepared.csv"
)

output_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_geographic_prepared.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "geographic_feature_report.txt"
)

country_summary_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "country_transaction_summary.csv"
)

df = pd.read_csv(input_file)

# Preserve original country column
df["Country_Original"] = df["Country"]

# Standardize whitespace
df["Country"] = df["Country"].astype(str).str.strip()

# Country validation
print("\nGEOGRAPHIC FEATURE PREPARATION")
print("================================")

print("\nMissing country values:",
      df["Country"].isna().sum())

print("Blank country values:",
      (df["Country"] == "").sum())

print("\nUnique countries:",
      df["Country"].nunique())

print("\nTop 15 countries by transaction records:")
country_summary = (
    df.groupby("Country")
    .size()
    .reset_index(name="Transaction_Records")
    .sort_values("Transaction_Records", ascending=False)
)

print(country_summary.head(15).to_string(index=False))

# Save country summary
country_summary.to_csv(country_summary_file, index=False)

# Save prepared dataset
df.to_csv(output_file, index=False)

report = f"""
GEOGRAPHIC FEATURE REPORT
=========================

Total records: {len(df)}

Missing country values:
{df["Country"].isna().sum()}

Blank country values:
{(df["Country"] == "").sum()}

Unique countries:
{df["Country"].nunique()}

Country transaction summary:
{country_summary.to_string(index=False)}
"""

report_file.write_text(report, encoding="utf-8")

print("\nPrepared dataset:", output_file)
print("Country summary:", country_summary_file)
print("Report:", report_file)
print("\nGEOGRAPHIC PREPARATION COMPLETED!")