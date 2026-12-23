
import pandas as pd
from pathlib import Path

# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
    / "customer_transaction_summary.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SEGMENT_FILE = OUTPUT_DIR / "customer_value_segmentation.csv"
SUMMARY_FILE = OUTPUT_DIR / "customer_value_segment_summary.csv"
TOP_FILE = OUTPUT_DIR / "top_20_customers_by_value.csv"
REPORT_FILE = OUTPUT_DIR / "customer_value_segmentation_report.txt"

# ============================================================
# LOAD DATA
# ============================================================

print("\nCUSTOMER VALUE SEGMENTATION ANALYSIS")
print("=" * 70)

df = pd.read_csv(INPUT_FILE)

print(f"\nCustomers loaded: {len(df):,}")

# ============================================================
# VALIDATE COLUMNS
# ============================================================

required_columns = [
    "Customer ID",
    "Unique_Invoices",
    "Positive_Sales_Value",
    "Cancellation_Indicator_Value",
    "Net_Transaction_Value",
    "Positive_Sales_Quantity"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# ============================================================
# DATA PREPARATION
# ============================================================

df["Positive_Sales_Value"] = pd.to_numeric(
    df["Positive_Sales_Value"],
    errors="coerce"
)

if df["Positive_Sales_Value"].isna().any():
    raise ValueError("Missing or invalid customer sales values found.")

if (df["Positive_Sales_Value"] < 0).any():
    raise ValueError("Negative positive-sales values found.")

if df["Customer ID"].isna().any():
    raise ValueError("Missing Customer IDs found.")

if df["Customer ID"].duplicated().any():
    raise ValueError("Duplicate customer records found.")

for col in [
    "Unique_Invoices",
    "Cancellation_Indicator_Value",
    "Net_Transaction_Value",
    "Positive_Sales_Quantity"
]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    ).fillna(0)

# ============================================================
# CALCULATE CUSTOMER VALUE QUARTILES
# ============================================================

q25 = df["Positive_Sales_Value"].quantile(0.25)
q50 = df["Positive_Sales_Value"].quantile(0.50)
q75 = df["Positive_Sales_Value"].quantile(0.75)

print("\nCUSTOMER VALUE THRESHOLDS")
print("-" * 70)

print(f"25th percentile: £{q25:,.2f}")
print(f"50th percentile: £{q50:,.2f}")
print(f"75th percentile: £{q75:,.2f}")

# ============================================================
# CUSTOMER VALUE SEGMENTATION
# ============================================================

def classify_customer_value(value):

    if value <= q25:
        return "Low Value"

    elif value <= q50:
        return "Medium Value"

    elif value <= q75:
        return "High Value"

    else:
        return "Top Value"


df["Customer_Value_Segment"] = (
    df["Positive_Sales_Value"].apply(classify_customer_value)
)

segment_order = [
    "Low Value",
    "Medium Value",
    "High Value",
    "Top Value"
]

df["Customer_Value_Segment"] = pd.Categorical(
    df["Customer_Value_Segment"],
    categories=segment_order,
    ordered=True
)

# ============================================================
# SEGMENT SUMMARY
# ============================================================

summary = (
    df.groupby(
        "Customer_Value_Segment",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Total_Invoices=("Unique_Invoices", "sum"),
        Total_Positive_Sales=("Positive_Sales_Value", "sum"),
        Total_Cancellation_Indicators=(
            "Cancellation_Indicator_Value",
            "sum"
        ),
        Total_Net_Transaction_Value=(
            "Net_Transaction_Value",
            "sum"
        ),
        Total_Positive_Quantity=(
            "Positive_Sales_Quantity",
            "sum"
        ),
        Minimum_Customer_Value=("Positive_Sales_Value", "min"),
        Maximum_Customer_Value=("Positive_Sales_Value", "max"),
        Average_Customer_Value=("Positive_Sales_Value", "mean"),
        Median_Customer_Value=("Positive_Sales_Value", "median")
    )
    .reset_index()
)

# ============================================================
# CALCULATE SEGMENT METRICS
# ============================================================

total_customers = df["Customer ID"].nunique()

total_revenue = df["Positive_Sales_Value"].sum()

summary["Customer_Share_Percent"] = (
    summary["Total_Customers"] / total_customers
) * 100

summary["Revenue_Share_Percent"] = (
    summary["Total_Positive_Sales"] / total_revenue
) * 100

summary["Average_Invoices_Per_Customer"] = (
    summary["Total_Invoices"]
    / summary["Total_Customers"].replace(0, pd.NA)
)

summary["Average_Sales_Per_Invoice"] = (
    summary["Total_Positive_Sales"]
    / summary["Total_Invoices"].replace(0, pd.NA)
)

# ============================================================
# TOP 20 CUSTOMERS BY POSITIVE SALES
# ============================================================

top_customers = df.sort_values(
    by="Positive_Sales_Value",
    ascending=False
).head(20)

# ============================================================
# SAVE OUTPUTS
# ============================================================

df.to_csv(SEGMENT_FILE, index=False)

summary.to_csv(SUMMARY_FILE, index=False)

top_customers.to_csv(TOP_FILE, index=False)

# ============================================================
# DISPLAY SEGMENT SUMMARY
# ============================================================

print("\nCUSTOMER VALUE SEGMENT SUMMARY")
print("-" * 70)

print(
    summary.to_string(
        index=False,
        formatters={
            "Total_Positive_Sales": lambda x: f"£{x:,.2f}",
            "Total_Cancellation_Indicators": lambda x: f"£{x:,.2f}",
            "Total_Net_Transaction_Value": lambda x: f"£{x:,.2f}",
            "Minimum_Customer_Value": lambda x: f"£{x:,.2f}",
            "Maximum_Customer_Value": lambda x: f"£{x:,.2f}",
            "Average_Customer_Value": lambda x: f"£{x:,.2f}",
            "Median_Customer_Value": lambda x: f"£{x:,.2f}",
            "Customer_Share_Percent": lambda x: f"{x:.2f}%",
            "Revenue_Share_Percent": lambda x: f"{x:.2f}%",
            "Average_Invoices_Per_Customer": lambda x: f"{x:.2f}",
            "Average_Sales_Per_Invoice": lambda x: f"£{x:,.2f}"
        }
    )
)

# ============================================================
# TOP CUSTOMERS
# ============================================================

print("\nTOP 20 CUSTOMERS BY POSITIVE SALES")
print("-" * 70)

print(
    top_customers[
        [
            "Customer ID",
            "Positive_Sales_Value",
            "Unique_Invoices",
            "Net_Transaction_Value"
        ]
    ].to_string(index=False)
)

# ============================================================
# KEY INSIGHTS
# ============================================================

top_segment = summary.loc[
    summary["Customer_Value_Segment"] == "Top Value"
].iloc[0]

highest_customer = top_customers.iloc[0]

print("\nKEY BUSINESS INSIGHTS")
print("-" * 70)

print(
    f"Highest customer positive sales: "
    f"£{highest_customer['Positive_Sales_Value']:,.2f}"
)

print(
    f"Highest-value customer ID: "
    f"{highest_customer['Customer ID']}"
)

print(
    f"Top Value customer count: "
    f"{int(top_segment['Total_Customers']):,}"
)

print(
    f"Top Value revenue contribution: "
    f"{top_segment['Revenue_Share_Percent']:.2f}%"
)

print(
    f"Average positive sales per Top Value customer: "
    f"£{top_segment['Average_Customer_Value']:,.2f}"
)

# ============================================================
# VALIDATION
# ============================================================

print("\nVALIDATION CHECKS")
print("-" * 70)

checks = {
    "All customers classified": (
        df["Customer_Value_Segment"].notna().all()
    ),

    "Customer count reconciliation": (
        summary["Total_Customers"].sum() == total_customers
    ),

    "Positive sales reconciliation": (
        abs(
            summary["Total_Positive_Sales"].sum()
            - total_revenue
        ) < 0.01
    ),

    "Customer share reconciliation": (
        abs(
            summary["Customer_Share_Percent"].sum() - 100
        ) < 0.0001
    ),

    "Revenue share reconciliation": (
        abs(
            summary["Revenue_Share_Percent"].sum() - 100
        ) < 0.0001
    ),

    "Four value segments created": (
        len(summary) == 4
    ),

    "Top customer ranking correct": (
        top_customers["Positive_Sales_Value"].is_monotonic_decreasing
    ),

    "Value segment ranges correctly classified": (
        (
            df.loc[
                df["Customer_Value_Segment"] == "Low Value",
                "Positive_Sales_Value"
            ].le(q25)
        ).all()
        and
        (
            df.loc[
                df["Customer_Value_Segment"] == "Medium Value",
                "Positive_Sales_Value"
            ].gt(q25)
            &
            df.loc[
                df["Customer_Value_Segment"] == "Medium Value",
                "Positive_Sales_Value"
            ].le(q50)
        ).all()
        and
        (
            df.loc[
                df["Customer_Value_Segment"] == "High Value",
                "Positive_Sales_Value"
            ].gt(q50)
            &
            df.loc[
                df["Customer_Value_Segment"] == "High Value",
                "Positive_Sales_Value"
            ].le(q75)
        ).all()
        and
        (
            df.loc[
                df["Customer_Value_Segment"] == "Top Value",
                "Positive_Sales_Value"
            ].gt(q75)
        ).all()
    ),

    "Top 20 output contains 20 customers": (
        len(top_customers) == min(20, total_customers)
    )
}

for name, result in checks.items():
    print(f"{name}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# SAVE TEXT REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("CUSTOMER VALUE SEGMENTATION ANALYSIS\n")
    report.write("=" * 70 + "\n\n")

    report.write(f"Total customers: {total_customers:,}\n")
    report.write(f"Total positive sales: £{total_revenue:,.2f}\n\n")

    report.write("VALUE THRESHOLDS\n")
    report.write("-" * 70 + "\n")
    report.write(f"25th percentile: £{q25:,.2f}\n")
    report.write(f"50th percentile: £{q50:,.2f}\n")
    report.write(f"75th percentile: £{q75:,.2f}\n\n")

    report.write("SEGMENT SUMMARY\n")
    report.write("-" * 70 + "\n")
    report.write(summary.to_string(index=False))

    report.write("\n\nTOP 20 CUSTOMERS\n")
    report.write("-" * 70 + "\n")
    report.write(top_customers.to_string(index=False))

    report.write("\n\nVALIDATION RESULTS\n")
    report.write("-" * 70 + "\n")

    for name, result in checks.items():
        report.write(
            f"{name}: {'PASSED' if result else 'FAILED'}\n"
        )

# ============================================================
# FINAL RESULT
# ============================================================

print("\nOUTPUT FILES")
print("-" * 70)

print(SEGMENT_FILE)
print(SUMMARY_FILE)
print(TOP_FILE)
print(REPORT_FILE)

if not all(checks.values()):
    raise ValueError(
        "One or more customer value validations failed."
    )

print("\nCUSTOMER VALUE SEGMENTATION COMPLETED SUCCESSFULLY!")