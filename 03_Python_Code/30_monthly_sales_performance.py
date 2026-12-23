
import pandas as pd
from pathlib import Path

# Project folder
base = Path(__file__).resolve().parent.parent

# Input dataset
input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

# Output folder
output_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "03_Sales_Performance"
)

output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "monthly_sales_performance.csv"
report_file = output_folder / "monthly_sales_performance_report.txt"

# Load dataset
df = pd.read_csv(input_file)

# Convert transaction date
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Create monthly period
df["Transaction_Month"] = (
    df["InvoiceDate"].dt.to_period("M").astype(str)
)

# Monthly positive sales
positive_sales = (
    df[df["Transaction_Value_Status"] == "Standard_Positive_Value"]
    .groupby("Transaction_Month")["Line_Amount"]
    .sum()
)

# Monthly cancellation-indicator value
cancellation_value = (
    df[df["Transaction_Value_Status"] == "Cancellation_Indicator_Negative_Value"]
    .groupby("Transaction_Month")["Line_Amount"]
    .sum()
)

# Monthly bad-debt adjustment
bad_debt_value = (
    df[df["Transaction_Value_Status"] == "Bad_Debt_Adjustment_Negative_Value"]
    .groupby("Transaction_Month")["Line_Amount"]
    .sum()
)

# Monthly zero-value records
zero_records = (
    df[df["Transaction_Value_Status"] == "Zero_Value_Transaction"]
    .groupby("Transaction_Month")
    .size()
)

# Combine monthly metrics
monthly = pd.DataFrame({
    "Positive_Sales_Value": positive_sales,
    "Cancellation_Indicator_Value": cancellation_value,
    "Bad_Debt_Adjustment_Value": bad_debt_value,
    "Zero_Value_Records": zero_records
}).fillna(0)

monthly["Net_Transaction_Value"] = (
    monthly["Positive_Sales_Value"]
    + monthly["Cancellation_Indicator_Value"]
    + monthly["Bad_Debt_Adjustment_Value"]
)

monthly = monthly.reset_index()

# Round monetary values
money_columns = [
    "Positive_Sales_Value",
    "Cancellation_Indicator_Value",
    "Bad_Debt_Adjustment_Value",
    "Net_Transaction_Value"
]

monthly[money_columns] = monthly[money_columns].round(2)

# Identify highest and lowest positive sales months
highest_month = monthly.loc[
    monthly["Positive_Sales_Value"].idxmax()
]

lowest_month = monthly.loc[
    monthly["Positive_Sales_Value"].idxmin()
]

# Display results
print("\nMONTHLY SALES PERFORMANCE ANALYSIS")
print("==================================")

print(monthly.to_string(index=False))

print("\nHIGHEST POSITIVE SALES MONTH")
print(highest_month.to_string())

print("\nLOWEST POSITIVE SALES MONTH")
print(lowest_month.to_string())

# Save monthly results
monthly.to_csv(output_file, index=False)

# Create report
report = f"""
MONTHLY SALES PERFORMANCE REPORT
================================

Total months analyzed: {len(monthly)}

Highest positive sales month:
{highest_month['Transaction_Month']}

Highest positive sales value:
{highest_month['Positive_Sales_Value']:.2f}

Lowest positive sales month:
{lowest_month['Transaction_Month']}

Lowest positive sales value:
{lowest_month['Positive_Sales_Value']:.2f}

Total positive sales value:
{monthly['Positive_Sales_Value'].sum():.2f}

Total cancellation-indicator value:
{monthly['Cancellation_Indicator_Value'].sum():.2f}

Total bad-debt adjustment value:
{monthly['Bad_Debt_Adjustment_Value'].sum():.2f}

Total net transaction value:
{monthly['Net_Transaction_Value'].sum():.2f}

Note:
Cancellation-indicator values are not independently
verified returns or refunds.

Net transaction value is not finalized accounting revenue.
2009 and 2011 are partial calendar years.
"""

report_file.write_text(report, encoding="utf-8")

print("\nMonthly KPI file saved:", output_file)
print("Monthly report saved:", report_file)

print("\nMONTHLY SALES PERFORMANCE ANALYSIS COMPLETED!")