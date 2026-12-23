
import pandas as pd
from pathlib import Path

print("\n" + "=" * 75)
print("COUNTRY-WISE SALES PERFORMANCE ANALYSIS")
print("=" * 75)

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
    / "country_transaction_value_summary.csv"
)

OUTPUT_DIR = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

df = pd.read_csv(INPUT_FILE)

print("\n1. LOADED COUNTRY SUMMARY")
print("Countries:", len(df))
print("Total transaction records:", df["Transaction_Records"].sum())

print("\n2. CALCULATING SALES PERFORMANCE")

total_positive_sales = df["Positive_Sales"].sum()

df["Sales_Contribution_Percent"] = (
    df["Positive_Sales"] / total_positive_sales * 100
)

df["Net_Value_Margin_Percent"] = (
    df["Total_Transaction_Value"]
    / df["Positive_Sales"].replace(0, pd.NA) * 100
)

df["Country_Sales_Rank"] = (
    df["Positive_Sales"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

df = df.sort_values(
    "Positive_Sales",
    ascending=False
).reset_index(drop=True)

print("\n3. TOP 15 COUNTRIES BY POSITIVE SALES")

columns = [
    "Country",
    "Transaction_Records",
    "Unique_Customers",
    "Positive_Sales",
    "Negative_Value",
    "Total_Transaction_Value",
    "Sales_Contribution_Percent",
    "Country_Sales_Rank"
]

print(
    df[columns].head(15).to_string(
        index=False,
        formatters={
            "Positive_Sales": "{:,.2f}".format,
            "Negative_Value": "{:,.2f}".format,
            "Total_Transaction_Value": "{:,.2f}".format,
            "Sales_Contribution_Percent": "{:.2f}%".format
        }
    )
)

print("\n4. UK VS INTERNATIONAL SALES")

uk_sales = df.loc[
    df["Country"] == "United Kingdom",
    "Positive_Sales"
].sum()

international_sales = total_positive_sales - uk_sales

comparison = pd.DataFrame({
    "Market": ["United Kingdom", "International"],
    "Positive_Sales": [uk_sales, international_sales]
})

comparison["Sales_Contribution_Percent"] = (
    comparison["Positive_Sales"] / total_positive_sales * 100
)

print(comparison.to_string(index=False))

print("\n5. TOP 5 COUNTRIES CONTRIBUTION")

top5_sales = df.head(5)["Positive_Sales"].sum()
top5_contribution = top5_sales / total_positive_sales * 100

print(f"Total positive sales: £{total_positive_sales:,.2f}")
print(f"Top 5 country sales: £{top5_sales:,.2f}")
print(f"Top 5 contribution: {top5_contribution:.2f}%")

print("\n6. VALIDATION")

print("Country count:", df["Country"].nunique())
print("Positive sales total:", round(total_positive_sales, 2))
print(
    "Contribution percentage total:",
    round(df["Sales_Contribution_Percent"].sum(), 4)
)

assert len(df) == 43
assert abs(df["Sales_Contribution_Percent"].sum() - 100) < 0.0001

print("Validation: PASSED")

print("\n7. SAVING OUTPUTS")

output_file = OUTPUT_DIR / "country_sales_performance_analysis.csv"

df.to_csv(
    output_file,
    index=False,
    float_format="%.12f"
)

comparison.to_csv(
    OUTPUT_DIR / "uk_vs_international_sales_comparison.csv",
    index=False,
    float_format="%.12f"
)

print("Saved:")
print("- country_sales_performance_analysis.csv")
print("- uk_vs_international_sales_comparison.csv")

print("\nCOUNTRY SALES PERFORMANCE ANALYSIS COMPLETED")
print("=" * 75)
