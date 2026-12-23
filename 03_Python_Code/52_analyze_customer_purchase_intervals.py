
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CUSTOMER PURCHASE INTERVAL ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DETAIL_FILE = OUTPUT_DIR / "customer_purchase_intervals.csv"
SUMMARY_FILE = OUTPUT_DIR / "customer_purchase_interval_summary.csv"
SEGMENT_FILE = OUTPUT_DIR / "customer_purchase_interval_segments.csv"
REPORT_FILE = OUTPUT_DIR / "customer_purchase_interval_report.txt"

print("\nCUSTOMER PURCHASE INTERVAL ANALYSIS")
print("=" * 75)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(INPUT_FILE, low_memory=False)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

print(f"Dataset rows: {len(df):,}")

# ------------------------------------------------------------
# 2. FILTER VALID CUSTOMER PURCHASES
# ------------------------------------------------------------

print("\n2. FILTERING VALID CUSTOMER PURCHASES")

purchase_data = df[
    (df["Customer ID"].notna())
    & (df["Invoice"].notna())
    & (df["InvoiceDate"].notna())
    & (
        df["Transaction_Value_Status"]
        == "Standard_Positive_Value"
    )
].copy()

purchase_data["Customer ID"] = (
    purchase_data["Customer ID"].astype("int64")
)

# One customer-invoice represents one purchase event.
customer_invoices = (
    purchase_data[
        ["Customer ID", "Invoice", "InvoiceDate"]
    ]
    .groupby(
        ["Customer ID", "Invoice"],
        as_index=False
    )
    .agg(
        InvoiceDate=("InvoiceDate", "min")
    )
)

customer_invoices = customer_invoices.sort_values(
    ["Customer ID", "InvoiceDate", "Invoice"]
).reset_index(drop=True)

print(f"Valid purchase records: {len(purchase_data):,}")
print(f"Unique customers: {purchase_data['Customer ID'].nunique():,}")
print(f"Distinct customer invoices: {len(customer_invoices):,}")

# ------------------------------------------------------------
# 3. CALCULATE PURCHASE INTERVALS
# ------------------------------------------------------------

print("\n3. CALCULATING PURCHASE INTERVALS")

customer_invoices["Previous_Purchase_Date"] = (
    customer_invoices.groupby("Customer ID")["InvoiceDate"]
    .shift(1)
)

customer_invoices["Days_Between_Purchases"] = (
    customer_invoices["InvoiceDate"]
    - customer_invoices["Previous_Purchase_Date"]
).dt.total_seconds() / 86400

interval_data = customer_invoices[
    customer_invoices["Days_Between_Purchases"].notna()
].copy()

interval_data["Days_Between_Purchases"] = (
    interval_data["Days_Between_Purchases"].round(2)
)

print(f"Total purchase events: {len(customer_invoices):,}")
print(f"Repeat purchase events with interval: {len(interval_data):,}")
print(
    "Customers with repeat purchases:",
    f"{interval_data['Customer ID'].nunique():,}"
)

# ------------------------------------------------------------
# 4. CUSTOMER-LEVEL INTERVAL SUMMARY
# ------------------------------------------------------------

print("\n4. CREATING CUSTOMER-LEVEL INTERVAL SUMMARY")

customer_interval_summary = (
    interval_data.groupby("Customer ID")
    .agg(
        Repeat_Purchase_Events=(
            "Days_Between_Purchases", "count"
        ),
        Average_Purchase_Interval_Days=(
            "Days_Between_Purchases", "mean"
        ),
        Median_Purchase_Interval_Days=(
            "Days_Between_Purchases", "median"
        ),
        Minimum_Purchase_Interval_Days=(
            "Days_Between_Purchases", "min"
        ),
        Maximum_Purchase_Interval_Days=(
            "Days_Between_Purchases", "max"
        )
    )
    .reset_index()
)

customer_interval_summary[
    [
        "Average_Purchase_Interval_Days",
        "Median_Purchase_Interval_Days"
    ]
] = customer_interval_summary[
    [
        "Average_Purchase_Interval_Days",
        "Median_Purchase_Interval_Days"
    ]
].round(2)

customer_interval_summary = customer_interval_summary.sort_values(
    "Average_Purchase_Interval_Days"
)

# ------------------------------------------------------------
# 5. OVERALL INTERVAL STATISTICS
# ------------------------------------------------------------

print("\n5. CALCULATING OVERALL INTERVAL STATISTICS")

overall_metrics = {
    "Total_Customers_With_Repeat_Purchases": (
        customer_interval_summary["Customer ID"].nunique()
    ),
    "Total_Repeat_Purchase_Intervals": len(interval_data),
    "Average_Interval_Days": (
        interval_data["Days_Between_Purchases"].mean()
    ),
    "Median_Interval_Days": (
        interval_data["Days_Between_Purchases"].median()
    ),
    "Minimum_Interval_Days": (
        interval_data["Days_Between_Purchases"].min()
    ),
    "Maximum_Interval_Days": (
        interval_data["Days_Between_Purchases"].max()
    )
}

for metric, value in overall_metrics.items():
    print(f"{metric}: {value}")

# ------------------------------------------------------------
# 6. CLASSIFY PURCHASE INTERVALS
# ------------------------------------------------------------

print("\n6. CLASSIFYING PURCHASE INTERVALS")

bins = [-np.inf, 7, 30, 90, 180, np.inf]

labels = [
    "Within 7 Days",
    "8-30 Days",
    "31-90 Days",
    "91-180 Days",
    "More Than 180 Days"
]

interval_data["Purchase_Interval_Segment"] = pd.cut(
    interval_data["Days_Between_Purchases"],
    bins=bins,
    labels=labels,
    right=True
)

segment_summary = (
    interval_data.groupby(
        "Purchase_Interval_Segment",
        observed=False
    )
    .agg(
        Purchase_Intervals=(
            "Days_Between_Purchases", "count"
        ),
        Unique_Customers=(
            "Customer ID", "nunique"
        ),
        Average_Interval_Days=(
            "Days_Between_Purchases", "mean"
        ),
        Median_Interval_Days=(
            "Days_Between_Purchases", "median"
        )
    )
    .reset_index()
)

segment_summary[
    ["Average_Interval_Days", "Median_Interval_Days"]
] = segment_summary[
    ["Average_Interval_Days", "Median_Interval_Days"]
].round(2)

segment_summary["Interval_Share_Percent"] = (
    segment_summary["Purchase_Intervals"]
    / len(interval_data)
    * 100
).round(2)

print("\nPURCHASE INTERVAL SEGMENT SUMMARY")
print("-" * 75)
print(segment_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. SAVE OUTPUT FILES
# ------------------------------------------------------------

print("\n7. SAVING OUTPUT FILES")

interval_data.to_csv(DETAIL_FILE, index=False)

customer_interval_summary.to_csv(
    SUMMARY_FILE,
    index=False
)

segment_summary.to_csv(
    SEGMENT_FILE,
    index=False
)

# ------------------------------------------------------------
# 8. VALIDATION
# ------------------------------------------------------------

print("\n8. VALIDATION")

checks = {
    "Only valid customer IDs included": (
        interval_data["Customer ID"].notna().all()
    ),

    "No missing purchase intervals": (
        interval_data["Days_Between_Purchases"].notna().all()
    ),

    "No negative purchase intervals": (
        (interval_data["Days_Between_Purchases"] >= 0).all()
    ),

    "Interval records reconcile": (
        len(interval_data)
        == len(customer_invoices)
        - customer_invoices.groupby("Customer ID").size().count()
    ),

    "Customer interval summary is unique": (
        customer_interval_summary["Customer ID"].is_unique
    ),

    "All interval segments are classified": (
        interval_data["Purchase_Interval_Segment"].notna().all()
    ),

    "Segment interval counts reconcile": (
        segment_summary["Purchase_Intervals"].sum()
        == len(interval_data)
    ),

    "Average intervals are non-negative": (
        (customer_interval_summary[
            "Average_Purchase_Interval_Days"
        ] >= 0).all()
    )
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

# ------------------------------------------------------------
# 9. GENERATE REPORT
# ------------------------------------------------------------

print("\n9. GENERATING ANALYSIS REPORT")

with open(REPORT_FILE, "w", encoding="utf-8") as file:

    file.write("CUSTOMER PURCHASE INTERVAL ANALYSIS REPORT\n")
    file.write("=" * 75 + "\n\n")

    file.write("OVERALL METRICS\n")
    file.write("-" * 75 + "\n")

    for metric, value in overall_metrics.items():
        file.write(f"{metric}: {value}\n")

    file.write("\nPURCHASE INTERVAL SEGMENTS\n")
    file.write("-" * 75 + "\n")
    file.write(segment_summary.to_string(index=False))

    file.write("\n\nCUSTOMER INTERVAL SUMMARY\n")
    file.write("-" * 75 + "\n")
    file.write(
        customer_interval_summary.describe(
            include="all"
        ).to_string()
    )

    file.write("\n\nVALIDATION RESULTS\n")
    file.write("-" * 75 + "\n")

    for name, result in checks.items():
        file.write(
            f"{'PASS' if result else 'FAIL'}: {name}\n"
        )

    file.write("\nMETHODOLOGY AND LIMITATIONS\n")
    file.write("-" * 75 + "\n")
    file.write(
        "Purchase events are distinct customer-invoice combinations.\n"
    )
    file.write(
        "The interval is the elapsed time in days between consecutive "
        "valid positive-value purchase invoices.\n"
    )
    file.write(
        "Only customers with at least two qualifying purchase invoices "
        "have a measurable purchase interval.\n"
    )
    file.write(
        "Interval segments are analytical groupings, not universal "
        "definitions of customer loyalty or churn.\n"
    )
    file.write(
        "Historical purchase intervals do not guarantee future "
        "customer behaviour.\n"
    )

print(f"\nReport saved: {REPORT_FILE}")

print("\nOUTPUT FILES")
print("-" * 75)
print(DETAIL_FILE)
print(SUMMARY_FILE)
print(SEGMENT_FILE)
print(REPORT_FILE)

print("\nCUSTOMER PURCHASE INTERVAL ANALYSIS COMPLETED.")
print("=" * 75)

if not all(checks.values()):
    raise ValueError(
        "One or more validation checks failed. "
        "Review the validation results."
    )