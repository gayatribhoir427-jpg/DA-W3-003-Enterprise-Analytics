
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# RFM CUSTOMER SEGMENTATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CUSTOMER_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

LIFETIME_FILE = CUSTOMER_DIR / "customer_lifetime_analysis.csv"
TRANSACTION_FILE = CUSTOMER_DIR / "customer_transaction_summary.csv"

OUTPUT_FILE = CUSTOMER_DIR / "customer_rfm_segmentation.csv"
SUMMARY_FILE = CUSTOMER_DIR / "rfm_segment_summary.csv"
TOP_FILE = CUSTOMER_DIR / "top_20_rfm_customers.csv"
REPORT_FILE = CUSTOMER_DIR / "rfm_analysis_report.txt"

print("\nRFM CUSTOMER SEGMENTATION")
print("=" * 70)

# ------------------------------------------------------------
# 1. LOAD CUSTOMER DATA
# ------------------------------------------------------------

print("\n1. LOADING CUSTOMER DATA")

lifetime = pd.read_csv(LIFETIME_FILE)
transactions = pd.read_csv(TRANSACTION_FILE)

required_lifetime = [
    "Customer ID",
    "Days_Since_Last_Purchase",
    "Unique_Invoices"
]

required_transactions = [
    "Customer ID",
    "Positive_Sales_Value"
]

for column in required_lifetime:
    if column not in lifetime.columns:
        raise ValueError(f"Missing column in lifetime file: {column}")

for column in required_transactions:
    if column not in transactions.columns:
        raise ValueError(f"Missing column in transaction file: {column}")

print(f"Lifetime records: {len(lifetime):,}")
print(f"Transaction records: {len(transactions):,}")

# ------------------------------------------------------------
# 2. SELECT AND MERGE CUSTOMER METRICS
# ------------------------------------------------------------

print("\n2. MERGING CUSTOMER METRICS")

rfm = lifetime[
    [
        "Customer ID",
        "Days_Since_Last_Purchase",
        "Unique_Invoices"
    ]
].merge(
    transactions[
        [
            "Customer ID",
            "Positive_Sales_Value"
        ]
    ],
    on="Customer ID",
    how="inner",
    validate="one_to_one"
)

rfm = rfm.rename(
    columns={
        "Days_Since_Last_Purchase": "Recency_Days",
        "Unique_Invoices": "Frequency",
        "Positive_Sales_Value": "Monetary_Value"
    }
)

rfm["Recency_Days"] = pd.to_numeric(
    rfm["Recency_Days"], errors="coerce"
)

rfm["Frequency"] = pd.to_numeric(
    rfm["Frequency"], errors="coerce"
)

rfm["Monetary_Value"] = pd.to_numeric(
    rfm["Monetary_Value"], errors="coerce"
)

rfm = rfm.dropna(
    subset=["Recency_Days", "Frequency", "Monetary_Value"]
).copy()

print(f"Customers included: {len(rfm):,}")

# ------------------------------------------------------------
# 3. CALCULATE RFM SCORES
# ------------------------------------------------------------

print("\n3. CALCULATING RFM SCORES")

# Rank-based quintile scoring.
# Scores range from 1 (lowest) to 5 (highest).
# Lower recency days receive a higher Recency score.

rfm["R_Score"] = np.ceil(
    rfm["Recency_Days"].rank(
        method="first",
        ascending=False,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

rfm["F_Score"] = np.ceil(
    rfm["Frequency"].rank(
        method="first",
        ascending=True,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

rfm["M_Score"] = np.ceil(
    rfm["Monetary_Value"].rank(
        method="first",
        ascending=True,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str)
    + rfm["F_Score"].astype(str)
    + rfm["M_Score"].astype(str)
)

rfm["RFM_Total_Score"] = (
    rfm["R_Score"]
    + rfm["F_Score"]
    + rfm["M_Score"]
)

# ------------------------------------------------------------
# 4. ASSIGN CUSTOMER SEGMENTS
# ------------------------------------------------------------

print("\n4. ASSIGNING CUSTOMER SEGMENTS")

def assign_segment(row):

    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 4:
        return "Loyal Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r == 5 and f == 1:
        return "New Customers"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif r <= 2 and f <= 2:
        return "Hibernating"

    else:
        return "Others"


rfm["RFM_Segment"] = rfm.apply(
    assign_segment,
    axis=1
)

# ------------------------------------------------------------
# 5. CREATE SEGMENT SUMMARY
# ------------------------------------------------------------

print("\n5. CREATING RFM SEGMENT SUMMARY")

summary = (
    rfm.groupby("RFM_Segment")
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Average_Recency_Days=("Recency_Days", "mean"),
        Average_Frequency=("Frequency", "mean"),
        Average_Monetary_Value=("Monetary_Value", "mean"),
        Total_Positive_Sales=("Monetary_Value", "sum"),
        Average_RFM_Score=("RFM_Total_Score", "mean")
    )
    .reset_index()
)

summary["Customer_Percentage"] = (
    summary["Total_Customers"]
    / rfm["Customer ID"].nunique()
    * 100
)

summary["Sales_Contribution_Percentage"] = (
    summary["Total_Positive_Sales"]
    / rfm["Monetary_Value"].sum()
    * 100
)

summary = summary.sort_values(
    "Total_Positive_Sales",
    ascending=False
)

# ------------------------------------------------------------
# 6. TOP 20 RFM CUSTOMERS
# ------------------------------------------------------------

print("\n6. IDENTIFYING TOP 20 RFM CUSTOMERS")

top_20 = (
    rfm.sort_values(
        ["RFM_Total_Score", "Monetary_Value"],
        ascending=[False, False]
    )
    .head(20)
)

# ------------------------------------------------------------
# 7. SAVE OUTPUT FILES
# ------------------------------------------------------------

print("\n7. SAVING OUTPUT FILES")

rfm.to_csv(OUTPUT_FILE, index=False)
summary.to_csv(SUMMARY_FILE, index=False)
top_20.to_csv(TOP_FILE, index=False)

# ------------------------------------------------------------
# 8. VALIDATION
# ------------------------------------------------------------

print("\n8. VALIDATION")

checks = {
    "One row per customer": (
        rfm["Customer ID"].is_unique
    ),

    "No missing RFM scores": (
        rfm[["R_Score", "F_Score", "M_Score"]]
        .notna().all().all()
    ),

    "All RFM scores between 1 and 5": (
        rfm[["R_Score", "F_Score", "M_Score"]]
        .isin([1, 2, 3, 4, 5])
        .all().all()
    ),

    "No missing customer segments": (
        rfm["RFM_Segment"].notna().all()
    ),

    "Segment customer counts reconcile": (
        summary["Total_Customers"].sum()
        == rfm["Customer ID"].nunique()
    ),

    "Segment sales reconcile": np.isclose(
        summary["Total_Positive_Sales"].sum(),
        rfm["Monetary_Value"].sum()
    ),

    "Top 20 contains at most 20 customers": (
        len(top_20) <= 20
    )
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

# ------------------------------------------------------------
# 9. DISPLAY RESULTS
# ------------------------------------------------------------

print("\nRFM SEGMENT SUMMARY")
print("-" * 70)

print(
    summary.round(2).to_string(index=False)
)

print("\nRFM SCORE DISTRIBUTION")
print("-" * 70)

for column in ["R_Score", "F_Score", "M_Score"]:
    print(f"\n{column}:")
    print(rfm[column].value_counts().sort_index().to_string())

print("\nTOP 20 RFM CUSTOMERS")
print("-" * 70)

print(
    top_20[
        [
            "Customer ID",
            "Recency_Days",
            "Frequency",
            "Monetary_Value",
            "RFM_Score",
            "RFM_Total_Score",
            "RFM_Segment"
        ]
    ].round(2).to_string(index=False)
)

# ------------------------------------------------------------
# 10. GENERATE TEXT REPORT
# ------------------------------------------------------------

total_customers = rfm["Customer ID"].nunique()
total_sales = rfm["Monetary_Value"].sum()

with open(REPORT_FILE, "w", encoding="utf-8") as file:

    file.write("RFM CUSTOMER SEGMENTATION REPORT\n")
    file.write("=" * 70 + "\n\n")

    file.write(f"Total Customers: {total_customers:,}\n")
    file.write(f"Total Positive Sales: {total_sales:,.2f}\n\n")

    file.write("RFM DEFINITIONS\n")
    file.write("-" * 70 + "\n")
    file.write("Recency: Days since last purchase.\n")
    file.write("Frequency: Number of distinct customer invoices.\n")
    file.write("Monetary: Total positive sales value.\n\n")

    file.write("SCORING METHOD\n")
    file.write("-" * 70 + "\n")
    file.write(
        "Rank-based quintile scoring from 1 to 5.\n"
        "A higher score represents better performance.\n"
        "Lower recency days receive a higher R score.\n\n"
    )

    file.write("SEGMENT SUMMARY\n")
    file.write("-" * 70 + "\n")
    file.write(summary.round(2).to_string(index=False))
    file.write("\n\n")

    file.write("VALIDATION RESULTS\n")
    file.write("-" * 70 + "\n")

    for name, result in checks.items():
        file.write(
            f"{'PASS' if result else 'FAIL'}: {name}\n"
        )

    file.write("\nSEGMENT INTERPRETATION\n")
    file.write("-" * 70 + "\n")
    file.write(
        "Segment labels are rule-based analytical categories, "
        "not universal industry standards.\n"
    )
    file.write(
        "RFM scores describe historical customer behaviour "
        "within this dataset.\n"
    )
    file.write(
        "The reference date for recency is 2011-12-09.\n"
    )

print("\nREPORT SAVED:")
print(REPORT_FILE)

print("\nOUTPUT FILES")
print("-" * 70)
print(OUTPUT_FILE)
print(SUMMARY_FILE)
print(TOP_FILE)
print(REPORT_FILE)

print("\nALL RFM ANALYSIS TASKS COMPLETED.")
print("=" * 70)

if not all(checks.values()):
    raise ValueError(
        "One or more validation checks failed. "
        "Review the results before proceeding."
    )