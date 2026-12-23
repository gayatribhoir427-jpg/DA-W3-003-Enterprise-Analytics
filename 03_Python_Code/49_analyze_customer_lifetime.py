
import pandas as pd
from pathlib import Path

# ============================================================
# PROJECT PATHS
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

LIFETIME_FILE = OUTPUT_DIR / "customer_lifetime_analysis.csv"
SUMMARY_FILE = OUTPUT_DIR / "customer_lifetime_summary.csv"
ACTIVITY_FILE = OUTPUT_DIR / "customer_activity_segments.csv"
REPORT_FILE = OUTPUT_DIR / "customer_lifetime_analysis_report.txt"

# ============================================================
# LOAD DATA
# ============================================================

print("\nCUSTOMER LIFETIME AND RELATIONSHIP ANALYSIS")
print("=" * 75)

df = pd.read_csv(INPUT_FILE)

print(f"\nMaster dataset rows loaded: {len(df):,}")

# ============================================================
# VALIDATE REQUIRED COLUMNS
# ============================================================

required_columns = [
    "Customer ID",
    "InvoiceDate",
    "Invoice"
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

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

# Customer analysis uses known customer IDs and valid dates.
eligible = df.dropna(
    subset=["Customer ID", "InvoiceDate"]
).copy()

eligible["Customer ID"] = eligible["Customer ID"].astype("int64")

print(f"Customer-linked records with valid dates: {len(eligible):,}")
print(f"Unique eligible customers: {eligible['Customer ID'].nunique():,}")

# ============================================================
# DEFINE DATASET REFERENCE DATE
# ============================================================

reference_date = eligible["InvoiceDate"].max().normalize()

print(f"\nDataset reference date: {reference_date.date()}")

# ============================================================
# CUSTOMER FIRST AND LAST PURCHASE DATES
# ============================================================

customer_lifetime = (
    eligible.groupby("Customer ID")
    .agg(
        First_Purchase_Date=("InvoiceDate", "min"),
        Last_Purchase_Date=("InvoiceDate", "max"),
        Transaction_Records=("InvoiceDate", "size"),
        Unique_Invoices=("Invoice", "nunique")
    )
    .reset_index()
)

# ============================================================
# CALCULATE RELATIONSHIP DURATION AND RECENCY
# ============================================================

customer_lifetime["First_Purchase_Date"] = (
    customer_lifetime["First_Purchase_Date"].dt.normalize()
)

customer_lifetime["Last_Purchase_Date"] = (
    customer_lifetime["Last_Purchase_Date"].dt.normalize()
)

customer_lifetime["Relationship_Duration_Days"] = (
    customer_lifetime["Last_Purchase_Date"]
    - customer_lifetime["First_Purchase_Date"]
).dt.days

customer_lifetime["Days_Since_Last_Purchase"] = (
    reference_date
    - customer_lifetime["Last_Purchase_Date"]
).dt.days

customer_lifetime["Customer_Tenure_Days"] = (
    reference_date
    - customer_lifetime["First_Purchase_Date"]
).dt.days

# ============================================================
# CUSTOMER RELATIONSHIP DURATION GROUPS
# ============================================================

def classify_relationship(days):

    if days <= 30:
        return "0-30 Days"

    elif days <= 90:
        return "31-90 Days"

    elif days <= 180:
        return "91-180 Days"

    elif days <= 365:
        return "181-365 Days"

    else:
        return "More Than 1 Year"


customer_lifetime["Relationship_Duration_Segment"] = (
    customer_lifetime["Relationship_Duration_Days"]
    .apply(classify_relationship)
)

# ============================================================
# CUSTOMER RECENCY GROUPS
# ============================================================

def classify_recency(days):

    if days <= 30:
        return "Active - Last 30 Days"

    elif days <= 90:
        return "Recent - 31 to 90 Days"

    elif days <= 180:
        return "Inactive - 91 to 180 Days"

    elif days <= 365:
        return "Dormant - 181 to 365 Days"

    else:
        return "Long Inactive - More Than 1 Year"


customer_lifetime["Customer_Recency_Segment"] = (
    customer_lifetime["Days_Since_Last_Purchase"]
    .apply(classify_recency)
)

# ============================================================
# ORDER SEGMENT CATEGORIES
# ============================================================

duration_order = [
    "0-30 Days",
    "31-90 Days",
    "91-180 Days",
    "181-365 Days",
    "More Than 1 Year"
]

recency_order = [
    "Active - Last 30 Days",
    "Recent - 31 to 90 Days",
    "Inactive - 91 to 180 Days",
    "Dormant - 181 to 365 Days",
    "Long Inactive - More Than 1 Year"
]

customer_lifetime["Relationship_Duration_Segment"] = pd.Categorical(
    customer_lifetime["Relationship_Duration_Segment"],
    categories=duration_order,
    ordered=True
)

customer_lifetime["Customer_Recency_Segment"] = pd.Categorical(
    customer_lifetime["Customer_Recency_Segment"],
    categories=recency_order,
    ordered=True
)

# ============================================================
# RELATIONSHIP DURATION SUMMARY
# ============================================================

duration_summary = (
    customer_lifetime.groupby(
        "Relationship_Duration_Segment",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Average_Relationship_Days=(
            "Relationship_Duration_Days", "mean"
        ),
        Minimum_Relationship_Days=(
            "Relationship_Duration_Days", "min"
        ),
        Maximum_Relationship_Days=(
            "Relationship_Duration_Days", "max"
        ),
        Average_Invoices=("Unique_Invoices", "mean")
    )
    .reset_index()
)

duration_summary["Customer_Share_Percent"] = (
    duration_summary["Total_Customers"]
    / len(customer_lifetime)
) * 100

# ============================================================
# RECENCY SUMMARY
# ============================================================

recency_summary = (
    customer_lifetime.groupby(
        "Customer_Recency_Segment",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Average_Days_Since_Last_Purchase=(
            "Days_Since_Last_Purchase", "mean"
        ),
        Minimum_Days_Since_Last_Purchase=(
            "Days_Since_Last_Purchase", "min"
        ),
        Maximum_Days_Since_Last_Purchase=(
            "Days_Since_Last_Purchase", "max"
        ),
        Average_Invoices=("Unique_Invoices", "mean")
    )
    .reset_index()
)

recency_summary["Customer_Share_Percent"] = (
    recency_summary["Total_Customers"]
    / len(customer_lifetime)
) * 100

# ============================================================
# TOP 20 LONGEST CUSTOMER RELATIONSHIPS
# ============================================================

longest_relationships = customer_lifetime.sort_values(
    by=[
        "Relationship_Duration_Days",
        "Unique_Invoices"
    ],
    ascending=[False, False]
).head(20)

# ============================================================
# TOP 20 MOST RECENT CUSTOMERS
# ============================================================

most_recent_customers = customer_lifetime.sort_values(
    by=[
        "Days_Since_Last_Purchase",
        "Unique_Invoices"
    ],
    ascending=[True, False]
).head(20)

# ============================================================
# SAVE OUTPUT FILES
# ============================================================

customer_lifetime.to_csv(LIFETIME_FILE, index=False)

duration_summary.to_csv(
    SUMMARY_FILE,
    index=False
)

recency_summary.to_csv(
    ACTIVITY_FILE,
    index=False
)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\nRELATIONSHIP DURATION SUMMARY")
print("-" * 75)

print(
    duration_summary.to_string(
        index=False,
        formatters={
            "Average_Relationship_Days": lambda x: f"{x:.2f}",
            "Customer_Share_Percent": lambda x: f"{x:.2f}%"
        }
    )
)

print("\nCUSTOMER RECENCY SUMMARY")
print("-" * 75)

print(
    recency_summary.to_string(
        index=False,
        formatters={
            "Average_Days_Since_Last_Purchase": lambda x: f"{x:.2f}",
            "Customer_Share_Percent": lambda x: f"{x:.2f}%"
        }
    )
)

# ============================================================
# KEY INSIGHTS
# ============================================================

print("\nKEY CUSTOMER RELATIONSHIP INSIGHTS")
print("-" * 75)

print(
    f"Total eligible customers: "
    f"{len(customer_lifetime):,}"
)

print(
    f"Average relationship duration: "
    f"{customer_lifetime['Relationship_Duration_Days'].mean():.2f} days"
)

print(
    f"Average customer tenure: "
    f"{customer_lifetime['Customer_Tenure_Days'].mean():.2f} days"
)

print(
    f"Average days since last purchase: "
    f"{customer_lifetime['Days_Since_Last_Purchase'].mean():.2f} days"
)

print(
    f"Longest relationship duration: "
    f"{customer_lifetime['Relationship_Duration_Days'].max():,} days"
)

print(
    f"Most recent customer purchase date: "
    f"{customer_lifetime['Last_Purchase_Date'].max().date()}"
)

# ============================================================
# VALIDATION CHECKS
# ============================================================

print("\nVALIDATION CHECKS")
print("-" * 75)

checks = {
    "All customer IDs present": (
        customer_lifetime["Customer ID"].notna().all()
    ),

    "One row per customer": (
        customer_lifetime["Customer ID"].is_unique
    ),

    "Customer count reconciliation": (
        customer_lifetime["Customer ID"].nunique()
        == eligible["Customer ID"].nunique()
    ),

    "No negative relationship duration": (
        customer_lifetime["Relationship_Duration_Days"].ge(0).all()
    ),

    "No negative recency values": (
        customer_lifetime["Days_Since_Last_Purchase"].ge(0).all()
    ),

    "First purchase not after last purchase": (
        (
            customer_lifetime["First_Purchase_Date"]
            <= customer_lifetime["Last_Purchase_Date"]
        ).all()
    ),

    "Relationship duration reconciliation": (
        (
            customer_lifetime["Relationship_Duration_Days"]
            ==
            (
                customer_lifetime["Last_Purchase_Date"]
                - customer_lifetime["First_Purchase_Date"]
            ).dt.days
        ).all()
    ),

    "Duration segment classification complete": (
        customer_lifetime["Relationship_Duration_Segment"].notna().all()
    ),

    "Recency segment classification complete": (
        customer_lifetime["Customer_Recency_Segment"].notna().all()
    ),

    "Duration customer count reconciliation": (
        duration_summary["Total_Customers"].sum()
        == len(customer_lifetime)
    ),

    "Recency customer count reconciliation": (
        recency_summary["Total_Customers"].sum()
        == len(customer_lifetime)
    )
}

for name, result in checks.items():
    print(f"{name}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# SAVE TEXT REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("CUSTOMER LIFETIME AND RELATIONSHIP ANALYSIS\n")
    report.write("=" * 75 + "\n\n")

    report.write(
        f"Reference date: {reference_date.date()}\n"
    )

    report.write(
        f"Total customers: {len(customer_lifetime):,}\n\n"
    )

    report.write("RELATIONSHIP DURATION SUMMARY\n")
    report.write("-" * 75 + "\n")
    report.write(duration_summary.to_string(index=False))

    report.write("\n\nCUSTOMER RECENCY SUMMARY\n")
    report.write("-" * 75 + "\n")
    report.write(recency_summary.to_string(index=False))

    report.write("\n\nKEY INSIGHTS\n")
    report.write("-" * 75 + "\n")

    report.write(
        f"Average relationship duration: "
        f"{customer_lifetime['Relationship_Duration_Days'].mean():.2f} days\n"
    )

    report.write(
        f"Average customer tenure: "
        f"{customer_lifetime['Customer_Tenure_Days'].mean():.2f} days\n"
    )

    report.write(
        f"Average days since last purchase: "
        f"{customer_lifetime['Days_Since_Last_Purchase'].mean():.2f} days\n"
    )

    report.write("\nVALIDATION RESULTS\n")
    report.write("-" * 75 + "\n")

    for name, result in checks.items():
        report.write(
            f"{name}: {'PASSED' if result else 'FAILED'}\n"
        )

# ============================================================
# FINAL RESULT
# ============================================================

print("\nOUTPUT FILES")
print("-" * 75)

print(LIFETIME_FILE)
print(SUMMARY_FILE)
print(ACTIVITY_FILE)
print(REPORT_FILE)

if not all(checks.values()):
    raise ValueError(
        "One or more customer lifetime validations failed."
    )

print("\nCUSTOMER LIFETIME ANALYSIS COMPLETED SUCCESSFULLY!")