
import pandas as pd
from pathlib import Path

# Project directory
base = Path(__file__).resolve().parent.parent

# Input dataset
input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

# Output directory
output_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "05_Product_Analysis"
)

output_folder.mkdir(parents=True, exist_ok=True)

# Output files
summary_file = output_folder / "product_performance_summary.csv"
sales_file = output_folder / "top_10_products_by_sales.csv"
quantity_file = output_folder / "top_10_products_by_quantity.csv"
report_file = output_folder / "product_performance_report.txt"

# Load dataset
df = pd.read_csv(input_file)

print("\nPRODUCT PERFORMANCE ANALYSIS")
print("=============================")

print("Total records:", len(df))
print("Unique products:", df["Product_Code"].nunique())

# Get the most frequent available description for each product
product_descriptions = (
    df.groupby("Product_Code")["Description"]
    .agg(
        lambda x: (
            x.dropna().mode().iloc[0]
            if not x.dropna().mode().empty
            else "DESCRIPTION UNAVAILABLE"
        )
    )
)

# Positive sales value by product
positive_sales = (
    df[df["Transaction_Value_Status"] == "Standard_Positive_Value"]
    .groupby("Product_Code")["Line_Amount"]
    .sum()
    .rename("Positive_Sales_Value")
)

# Positive quantity by product
positive_quantity = (
    df[df["Transaction_Value_Status"] == "Standard_Positive_Value"]
    .groupby("Product_Code")["Quantity"]
    .sum()
    .rename("Positive_Quantity_Sold")
)

# Cancellation-indicator value by product
cancellation_value = (
    df[
        df["Transaction_Value_Status"]
        == "Cancellation_Indicator_Negative_Value"
    ]
    .groupby("Product_Code")["Line_Amount"]
    .sum()
    .rename("Cancellation_Indicator_Value")
)

# Number of transaction records by product
transaction_records = (
    df.groupby("Product_Code")
    .size()
    .rename("Total_Transaction_Records")
)

# Combine product metrics
product_summary = pd.concat(
    [
        product_descriptions.rename("Product_Description"),
        positive_sales,
        positive_quantity,
        cancellation_value,
        transaction_records
    ],
    axis=1
).fillna(0)

product_summary = product_summary.reset_index()

# Round monetary values
product_summary["Positive_Sales_Value"] = (
    product_summary["Positive_Sales_Value"].round(2)
)

product_summary["Cancellation_Indicator_Value"] = (
    product_summary["Cancellation_Indicator_Value"].round(2)
)

# Rank products by positive sales
top_sales = (
    product_summary
    .sort_values("Positive_Sales_Value", ascending=False)
    .head(10)
    .reset_index(drop=True)
)

top_sales.insert(0, "Sales_Rank", range(1, len(top_sales) + 1))

# Rank products by positive quantity
top_quantity = (
    product_summary
    .sort_values("Positive_Quantity_Sold", ascending=False)
    .head(10)
    .reset_index(drop=True)
)

top_quantity.insert(
    0, "Quantity_Rank", range(1, len(top_quantity) + 1)
)

# Display results
print("\nTOP 10 PRODUCTS BY POSITIVE SALES VALUE")
print("=======================================")

print(
    top_sales[
        [
            "Sales_Rank",
            "Product_Code",
            "Product_Description",
            "Positive_Sales_Value"
        ]
    ].to_string(index=False)
)

print("\nTOP 10 PRODUCTS BY POSITIVE QUANTITY")
print("===================================")

print(
    top_quantity[
        [
            "Quantity_Rank",
            "Product_Code",
            "Product_Description",
            "Positive_Quantity_Sold"
        ]
    ].to_string(index=False)
)

# Save CSV files
product_summary.to_csv(summary_file, index=False)
top_sales.to_csv(sales_file, index=False)
top_quantity.to_csv(quantity_file, index=False)

# Create report
report = f"""
PRODUCT PERFORMANCE ANALYSIS REPORT
===================================

Total unique products: {len(product_summary)}

Top product by positive sales:
{top_sales.iloc[0]['Product_Description']}

Top product positive sales value:
{top_sales.iloc[0]['Positive_Sales_Value']:.2f}

Top product by positive quantity:
{top_quantity.iloc[0]['Product_Description']}

Top product positive quantity:
{top_quantity.iloc[0]['Positive_Quantity_Sold']}

Total positive sales value across products:
{product_summary['Positive_Sales_Value'].sum():.2f}

Total positive quantity across products:
{product_summary['Positive_Quantity_Sold'].sum()}

Note:
Positive sales and quantity exclude cancellation-indicator,
zero-value and bad-debt adjustment records.

Cancellation-indicator values are not independently
verified returns or refunds.
"""

report_file.write_text(report, encoding="utf-8")

print("\nOUTPUT FILES SAVED")
print("==================")
print("Product summary:", summary_file)
print("Top products by sales:", sales_file)
print("Top products by quantity:", quantity_file)
print("Report:", report_file)

print("\nPRODUCT PERFORMANCE ANALYSIS COMPLETED!")