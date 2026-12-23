
import pandas as pd
from pathlib import Path

print("\n" + "=" * 75)
print("COUNTRY-WISE CUSTOMER PERFORMANCE ANALYSIS")
print("=" * 75)

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Dataset rows:", f"{len(df):,}")

print("\n2. FILTERING VALID CUSTOMER PURCHASE RECORDS")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

valid = df[
    (df["Customer ID"].notna())
    & (df["Invoice"].notna())
    & (df["InvoiceDate"].notna())
    & (df["Transaction_Value_Status"] == "Standard_Positive_Value")
].copy()

print("Valid positive sales records:", f"{len(valid):,}")
print("Unique customers:", valid["Customer ID"].nunique())
print("Countries:", valid["Country"].nunique())

print("\n3. CREATING COUNTRY-WISE CUSTOMER SUMMARY")

country_summary = (
    valid.groupby("Country")
    .agg(
        Unique_Customers=("Customer ID", "nunique"),
        Customer_Invoice_Count=("Invoice", "nunique"),
        Positive_Sales=("Line_Amount", "sum"),
        Transaction_Records=("Line_Amount", "size"),
        Average_Order_Line_Value=("Line_Amount", "mean")
    )
    .reset_index()
)

country_summary["Average_Sales_Per_Customer"] = (
    country_summary["Positive_Sales"]
    / country_summary["Unique_Customers"]
)

total_customers = valid["Customer ID"].nunique()
total_sales = valid["Line_Amount"].sum()

country_summary["Customer_Contribution_Percent"] = (
    country_summary["Unique_Customers"]
    / total_customers * 100
)

country_summary["Sales_Contribution_Percent"] = (
    country_summary["Positive_Sales"]
    / total_sales * 100
)

country_summary["Customer_Sales_Rank"] = (
    country_summary["Positive_Sales"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

country_summary = country_summary.sort_values(
    "Positive_Sales",
    ascending=False
).reset_index(drop=True)

print("\n4. TOP 15 COUNTRIES BY CUSTOMER POSITIVE SALES")

display_columns = [
    "Country",
    "Unique_Customers",
    "Customer_Invoice_Count",
    "Positive_Sales",
    "Average_Sales_Per_Customer",
    "Customer_Contribution_Percent",
    "Sales_Contribution_Percent"
]

print(
    country_summary[display_columns]
    .head(15)
    .to_string(
        index=False,
        formatters={
            "Positive_Sales": "{:,.2f}".format,
            "Average_Sales_Per_Customer": "{:,.2f}".format,
            "Customer_Contribution_Percent": "{:.2f}%".format,
            "Sales_Contribution_Percent": "{:.2f}%".format
        }
    )
)

print("\n5. COUNTRIES WITH HIGHEST SALES PER CUSTOMER")

top_value_countries = (
    country_summary[
        country_summary["Unique_Customers"] >= 10
    ]
    .sort_values(
        "Average_Sales_Per_Customer",
        ascending=False
    )
)

print(
    top_value_countries[
        [
            "Country",
            "Unique_Customers",
            "Positive_Sales",
            "Average_Sales_Per_Customer"
        ]
    ]
    .head(10)
    .to_string(
        index=False,
        formatters={
            "Positive_Sales": "{:,.2f}".format,
            "Average_Sales_Per_Customer": "{:,.2f}".format
        }
    )
)

print("\n6. VALIDATION")

print("Country summary rows:", len(country_summary))
print("Unique countries:", country_summary["Country"].nunique())
print("Customer total:", total_customers)
print("Positive sales total:", round(total_sales, 2))

print(
    "Customer contribution percentage:",
    round(country_summary["Customer_Contribution_Percent"].sum(), 4)
)

print(
    "Sales contribution percentage:",
    round(country_summary["Sales_Contribution_Percent"].sum(), 4)
)

assert country_summary["Country"].nunique() == 41
assert abs(country_summary["Positive_Sales"].sum() - total_sales) < 0.01
assert abs(
    country_summary["Sales_Contribution_Percent"].sum() - 100
) < 0.0001

print("All validation checks PASSED")

print("\n7. SAVING OUTPUT")

output_file = (
    OUTPUT_DIR / "country_customer_performance_analysis.csv"
)

country_summary.to_csv(
    output_file,
    index=False,
    float_format="%.12f"
)

print("Saved: country_customer_performance_analysis.csv")

print("\nCOUNTRY-WISE CUSTOMER PERFORMANCE ANALYSIS COMPLETED")
print("=" * 75)
