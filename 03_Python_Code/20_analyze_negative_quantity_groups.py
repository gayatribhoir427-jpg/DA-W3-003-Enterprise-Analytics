
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_investigation.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_group_analysis.txt"
)

df = pd.read_csv(input_file)

print("\nNEGATIVE-QUANTITY GROUP ANALYSIS")
print("================================")

# Compare invoice type and price
print("\n1. Invoice type vs price classification:")

df["Price_Group"] = df["Price"].apply(
    lambda x: "Zero_Price" if x == 0 else "Non_Zero_Price"
)

price_comparison = pd.crosstab(
    df["Invoice_Type"],
    df["Price_Group"]
)

print(price_comparison)

# Compare invoice type and missing descriptions
print("\n2. Missing descriptions by invoice type:")

description_comparison = pd.crosstab(
    df["Invoice_Type"],
    df["Description"].isna()
)

print(description_comparison)

# Top descriptions for each invoice group
print("\n3. Top descriptions in C-prefixed invoices:")

c_group = df[df["Invoice_Type"] == "C_Prefixed_Invoice"]

print(c_group["Description"].value_counts().head(15))

print("\n4. Top descriptions in other invoices:")

other_group = df[df["Invoice_Type"] == "Other_Invoice"]

print(other_group["Description"].value_counts().head(15))

# Save results
report = f"""
NEGATIVE-QUANTITY GROUP ANALYSIS
================================

Invoice type vs price:
{price_comparison.to_string()}

Missing descriptions by invoice type:
{description_comparison.to_string()}

Top descriptions in C-prefixed invoices:
{c_group['Description'].value_counts().head(15).to_string()}

Top descriptions in other invoices:
{other_group['Description'].value_counts().head(15).to_string()}
"""

report_file.write_text(report, encoding="utf-8")

print(f"\nReport saved: {report_file}")
print("\nGROUP ANALYSIS COMPLETED!")