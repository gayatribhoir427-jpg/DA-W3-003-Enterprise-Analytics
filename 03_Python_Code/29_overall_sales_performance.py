
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

output_file = (
    base / "06_Exploratory_Data_Analysis" /
    "03_Sales_Performance" /
    "overall_sales_performance.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "03_Sales_Performance" /
    "overall_sales_performance_report.txt"
)

df = pd.read_csv(input_file)

# Calculate overall KPIs
total_records = len(df)

positive_sales = df.loc[
    df["Transaction_Value_Status"] == "Standard_Positive_Value",
    "Line_Amount"
].sum()

cancellation_value = df.loc[
    df["Transaction_Value_Status"] == "Cancellation_Indicator_Negative_Value",
    "Line_Amount"
].sum()

bad_debt_value = df.loc[
    df["Transaction_Value_Status"] == "Bad_Debt_Adjustment_Negative_Value",
    "Line_Amount"
].sum()

zero_value_records = (
    df["Transaction_Value_Status"] == "Zero_Value_Transaction"
).sum()

net_transaction_value = df["Line_Amount"].sum()

unique_invoices = df["Invoice"].nunique()

unique_customers = df["Customer ID"].nunique()

unique_products = df["Product_Code"].nunique()

positive_quantity = df.loc[
    df["Quantity"] > 0, "Quantity"
].sum()

negative_quantity = df.loc[
    df["Quantity"] < 0, "Quantity"
].sum()

# KPI summary
kpis = {
    "Total_Transaction_Records": total_records,
    "Positive_Sales_Value": round(positive_sales, 2),
    "Cancellation_Indicator_Value": round(cancellation_value, 2),
    "Bad_Debt_Adjustment_Value": round(bad_debt_value, 2),
    "Zero_Value_Records": zero_value_records,
    "Net_Transaction_Value": round(net_transaction_value, 2),
    "Unique_Invoices": unique_invoices,
    "Unique_Customers": unique_customers,
    "Unique_Products": unique_products,
    "Positive_Quantity_Total": positive_quantity,
    "Negative_Quantity_Total": negative_quantity
}

print("\nOVERALL SALES PERFORMANCE ANALYSIS")
print("==================================")

for name, value in kpis.items():
    print(f"{name}: {value}")

# Save KPI summary
kpi_df = pd.DataFrame(
    list(kpis.items()),
    columns=["KPI", "Value"]
)

kpi_df.to_csv(output_file, index=False)

# Save report
report = f"""
OVERALL SALES PERFORMANCE REPORT
================================

Total transaction records: {total_records}

Positive sales value: {positive_sales:.2f}

Cancellation-indicator value: {cancellation_value:.2f}

Bad-debt adjustment value: {bad_debt_value:.2f}

Zero-value records: {zero_value_records}

Net transaction value: {net_transaction_value:.2f}

Unique invoices: {unique_invoices}

Unique customers: {unique_customers}

Unique products: {unique_products}

Positive quantity total: {positive_quantity}

Negative quantity total: {negative_quantity}

Note:
These are dataset-level transaction metrics.
Cancellation-indicator values are not independently
verified returns or refunds.
"""

report_file.write_text(report, encoding="utf-8")

print("\nKPI file saved:", output_file)
print("Report saved:", report_file)

print("\nOVERALL SALES PERFORMANCE ANALYSIS COMPLETED!")