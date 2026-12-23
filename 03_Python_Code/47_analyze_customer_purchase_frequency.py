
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

SEGMENT_FILE = OUTPUT_DIR / "customer_purchase_frequency_segmentation.csv"
SUMMARY_FILE = OUTPUT_DIR / "customer_purchase_frequency_summary.csv"
TOP_FILE = OUTPUT_DIR / "top_20_high_frequency_customers.csv"
REPORT_FILE = OUTPUT_DIR / "customer_purchase_frequency_report.txt"

# ============================================================
# LOAD DATA
# ============================================================

print("\nCUSTOMER PURCHASE FREQUENCY ANALYSIS")
print("=" * 70)

df = pd.read_csv(INPUT_FILE)

print(f"\nCustomers loaded: {len(df):,}")

# ============================================================
# VALIDATE REQUIRED COLUMNS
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
    raise ValueError(f"Missing columns: {missing_columns}")

# ============================================================
# DATA PREPARATION
# ============================================================

df["Unique_Invoices"] = pd.to_numeric(
    df["Unique_Invoices"],
    errors="coerce"
)

for col in [
    "Positive_Sales_Value",
    "Cancellation_Indicator_Value",
    "Net_Transaction_Value",
    "Positive_Sales_Quantity"
]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    ).fillna(0)

if df["Unique_Invoices"].isna().any():
    raise ValueError("Missing invoice counts found.")

if (df["Unique_Invoices"] < 1).any():
    raise ValueError("Invalid invoice count found.")

# ============================================================
# CUSTOMER FREQUENCY SEGMENTATION
# ============================================================

def classify_frequency(invoice_count):

    if invoice_count == 1:
        return "One-Time"

    elif invoice_count <= 5:
        return "Low Frequency"

    elif invoice_count <= 15:
        return "Medium Frequency"

    elif invoice_count <= 50:
        return "High Frequency"

    else:
        return "Very High Frequency"


df["Purchase_Frequency_Segment"] = (
    df["Unique_Invoices"].apply(classify_frequency)
)

segment_order = [
    "One-Time",
    "Low Frequency",
    "Medium Frequency",
    "High Frequency",
    "Very High Frequency"
]

df["Purchase_Frequency_Segment"] = pd.Categorical(
    df["Purchase_Frequency_Segment"],
    categories=segment_order,
    ordered=True
)

# ============================================================
# SEGMENT SUMMARY
# ============================================================

summary = (
    df.groupby(
        "Purchase_Frequency_Segment",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Total_Invoices=("Unique_Invoices", "sum"),
        Minimum_Invoices=("Unique_Invoices", "min"),
        Maximum_Invoices=("Unique_Invoices", "max"),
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
        )
    )
    .reset_index()
)

# ============================================================
# CALCULATE METRICS
# ============================================================

total_customers = df["Customer ID"].nunique()

total_invoices = df["Unique_Invoices"].sum()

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

summary["Average_Positive_Sales_Per_Customer"] = (
    summary["Total_Positive_Sales"]
    / summary["Total_Customers"].replace(0, pd.NA)
)

summary["Average_Positive_Sales_Per_Invoice"] = (
    summary["Total_Positive_Sales"]
    / summary["Total_Invoices"].replace(0, pd.NA)
)

# ============================================================
# TOP HIGH-FREQUENCY CUSTOMERS
# ============================================================

top_customers = df.sort_values(
    by="Unique_Invoices",
    ascending=False
).head(20)

# ============================================================
# SAVE DATASETS
# ============================================================

df.to_csv(SEGMENT_FILE, index=False)

summary.to_csv(SUMMARY_FILE, index=False)

top_customers.to_csv(TOP_FILE, index=False)

# ============================================================
# DISPLAY SUMMARY
# ============================================================

print("\nPURCHASE FREQUENCY SEGMENT SUMMARY")
print("-" * 70)

print(
    summary.to_string(
        index=False,
        formatters={
            "Total_Positive_Sales": lambda x: f"£{x:,.2f}",
            "Total_Cancellation_Indicators": lambda x: f"£{x:,.2f}",
            "Total_Net_Transaction_Value": lambda x: f"£{x:,.2f}",
            "Customer_Share_Percent": lambda x: f"{x:.2f}%",
            "Revenue_Share_Percent": lambda x: f"{x:.2f}%",
            "Average_Invoices_Per_Customer": lambda x: f"{x:.2f}",
            "Average_Positive_Sales_Per_Customer": lambda x: f"£{x:,.2f}",
            "Average_Positive_Sales_Per_Invoice": lambda x: f"£{x:,.2f}"
        }
    )
)

# ============================================================
# TOP CUSTOMERS
# ============================================================

print("\nTOP 20 CUSTOMERS BY PURCHASE FREQUENCY")
print("-" * 70)

print(
    top_customers[
        [
            "Customer ID",
            "Unique_Invoices",
            "Positive_Sales_Value",
            "Positive_Sales_Quantity"
        ]
    ].to_string(index=False)
)

# ============================================================
# BUSINESS INSIGHTS
# ============================================================

highest_frequency = df.loc[
    df["Unique_Invoices"].idxmax()
]

print("\nKEY BUSINESS INSIGHTS")
print("-" * 70)

print(
    f"Highest invoice count: "
    f"{int(highest_frequency['Unique_Invoices']):,}"
)

print(
    f"Customer ID with highest invoice count: "
    f"{highest_frequency['Customer ID']}"
)

print(
    f"Customers with more than 50 invoices: "
    f"{(df['Unique_Invoices'] > 50).sum():,}"
)

print(
    f"Average invoices per customer: "
    f"{df['Unique_Invoices'].mean():.2f}"
)

# ============================================================
# VALIDATION
# ============================================================

print("\nVALIDATION CHECKS")
print("-" * 70)

checks = {
    "All customers classified": (
        df["Purchase_Frequency_Segment"].notna().all()
    ),

    "Customer count reconciliation": (
        summary["Total_Customers"].sum() == total_customers
    ),

    "Invoice count reconciliation": (
        summary["Total_Invoices"].sum() == total_invoices
    ),

    "Positive sales reconciliation": (
        abs(
            summary["Total_Positive_Sales"].sum()
            - total_revenue
        ) < 0.01
    ),

    "Customer percentage reconciliation": (
        abs(summary["Customer_Share_Percent"].sum() - 100) < 0.0001
    ),

    "Revenue percentage reconciliation": (
        abs(summary["Revenue_Share_Percent"].sum() - 100) < 0.0001
    ),

    "Frequency ranges correctly classified": (
        (
            df.loc[
                df["Purchase_Frequency_Segment"] == "One-Time",
                "Unique_Invoices"
            ].eq(1)
        ).all()
        and
        (
            df.loc[
                df["Purchase_Frequency_Segment"] == "Low Frequency",
                "Unique_Invoices"
            ].between(2, 5)
        ).all()
        and
        (
            df.loc[
                df["Purchase_Frequency_Segment"] == "Medium Frequency",
                "Unique_Invoices"
            ].between(6, 15)
        ).all()
        and
        (
            df.loc[
                df["Purchase_Frequency_Segment"] == "High Frequency",
                "Unique_Invoices"
            ].between(16, 50)
        ).all()
        and
        (
            df.loc[
                df["Purchase_Frequency_Segment"] == "Very High Frequency",
                "Unique_Invoices"
            ].gt(50)
        ).all()
    ),

    "Top 20 output contains 20 customers": (
        len(top_customers) == min(20, total_customers)
    )
}

for name, result in checks.items():
    print(f"{name}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# SAVE REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("CUSTOMER PURCHASE FREQUENCY ANALYSIS\n")
    report.write("=" * 70 + "\n\n")

    report.write(f"Total customers: {total_customers:,}\n")
    report.write(f"Total invoices: {total_invoices:,}\n")
    report.write(f"Positive sales: £{total_revenue:,.2f}\n\n")

    report.write("PURCHASE FREQUENCY SEGMENTS\n")
    report.write("-" * 70 + "\n")
    report.write(summary.to_string(index=False))

    report.write("\n\nTOP 20 HIGH-FREQUENCY CUSTOMERS\n")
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
        "One or more purchase frequency validations failed."
    )

print("\nCUSTOMER PURCHASE FREQUENCY ANALYSIS COMPLETED SUCCESSFULLY!")