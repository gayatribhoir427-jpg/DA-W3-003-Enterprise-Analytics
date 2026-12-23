
import pandas as pd
from pathlib import Path

print("\n" + "=" * 75)
print("COUNTRY-WISE TRANSACTION BEHAVIOUR ANALYSIS")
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

df = pd.read_csv(INPUT_FILE, low_memory=False)

print("\n1. DATASET LOADED")
print("Total records:", f"{len(df):,}")

print("\n2. CLASSIFYING TRANSACTION VALUES")

country_analysis = (
    df.groupby("Country")
    .agg(
        Transaction_Records=("Line_Amount", "size"),
        Positive_Sales=(
            "Line_Amount",
            lambda x: x[x > 0].sum()
        ),
        Cancellation_Indicator_Value=(
            "Line_Amount",
            lambda x: x[df.loc[x.index, "Transaction_Value_Status"]
                        == "Cancellation_Indicator_Negative_Value"].sum()
        ),
        Zero_Value_Records=(
            "Transaction_Value_Status",
            lambda x: (x == "Zero_Value_Transaction").sum()
        ),
        Bad_Debt_Adjustment_Value=(
            "Line_Amount",
            lambda x: x[df.loc[x.index, "Transaction_Value_Status"]
                        == "Bad_Debt_Adjustment_Negative_Value"].sum()
        )
    )
    .reset_index()
)

print("\n3. CALCULATING COUNTRY TRANSACTION METRICS")

country_analysis["Net_Transaction_Value"] = (
    country_analysis["Positive_Sales"]
    + country_analysis["Cancellation_Indicator_Value"]
    + country_analysis["Bad_Debt_Adjustment_Value"]
)

country_analysis["Cancellation_to_Sales_Percent"] = (
    country_analysis["Cancellation_Indicator_Value"].abs()
    / country_analysis["Positive_Sales"].replace(0, pd.NA)
    * 100
)

country_analysis["Positive_Sales_Contribution_Percent"] = (
    country_analysis["Positive_Sales"]
    / country_analysis["Positive_Sales"].sum() * 100
)

country_analysis = country_analysis.sort_values(
    "Cancellation_to_Sales_Percent",
    ascending=False,
    na_position="last"
).reset_index(drop=True)

print("\n4. TOP 15 COUNTRIES BY CANCELLATION-INDICATOR RATIO")

display_columns = [
    "Country",
    "Transaction_Records",
    "Positive_Sales",
    "Cancellation_Indicator_Value",
    "Cancellation_to_Sales_Percent",
    "Zero_Value_Records"
]

print(
    country_analysis[display_columns]
    .head(15)
    .to_string(
        index=False,
        formatters={
            "Positive_Sales": "{:,.2f}".format,
            "Cancellation_Indicator_Value": "{:,.2f}".format,
            "Cancellation_to_Sales_Percent": "{:.2f}%".format
        }
    )
)

print("\n5. OVERALL TRANSACTION METRICS")

total_positive = country_analysis["Positive_Sales"].sum()

total_cancellation = (
    country_analysis["Cancellation_Indicator_Value"].sum()
)

total_bad_debt = (
    country_analysis["Bad_Debt_Adjustment_Value"].sum()
)

total_net = country_analysis["Net_Transaction_Value"].sum()

overall_ratio = abs(total_cancellation) / total_positive * 100

print(f"Positive sales: £{total_positive:,.2f}")
print(f"Cancellation-indicator value: £{total_cancellation:,.2f}")
print(f"Bad debt adjustment value: £{total_bad_debt:,.2f}")
print(f"Net transaction value: £{total_net:,.2f}")
print(f"Overall cancellation-indicator ratio: {overall_ratio:.2f}%")

print("\n6. VALIDATION")

print("Countries:", country_analysis["Country"].nunique())
print("Total transaction records:", country_analysis["Transaction_Records"].sum())
print("Zero-value records:", country_analysis["Zero_Value_Records"].sum())

assert country_analysis["Country"].nunique() == 43
assert country_analysis["Transaction_Records"].sum() == len(df)
assert abs(total_positive - 20476634.02) < 0.01
assert abs(total_cancellation - (-1462424.18)) < 0.01
assert abs(total_bad_debt - (-158676.14)) < 0.01

print("All validation checks PASSED")

print("\n7. SAVING COUNTRY TRANSACTION ANALYSIS")

output_file = (
    OUTPUT_DIR / "country_transaction_behaviour_analysis.csv"
)

country_analysis.to_csv(
    output_file,
    index=False,
    float_format="%.12f"
)

print("Saved: country_transaction_behaviour_analysis.csv")

print("\nCOUNTRY TRANSACTION BEHAVIOUR ANALYSIS COMPLETED")
print("=" * 75)
