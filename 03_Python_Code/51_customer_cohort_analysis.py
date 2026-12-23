
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CUSTOMER COHORT ANALYSIS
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

COHORT_MATRIX_FILE = OUTPUT_DIR / "customer_cohort_retention_matrix.csv"
COHORT_PERCENT_FILE = OUTPUT_DIR / "customer_cohort_retention_percentage.csv"
COHORT_SIZE_FILE = OUTPUT_DIR / "customer_cohort_sizes.csv"
COHORT_REPORT_FILE = OUTPUT_DIR / "customer_cohort_analysis_report.txt"

print("\nCUSTOMER COHORT ANALYSIS")
print("=" * 75)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(INPUT_FILE, low_memory=False)

print(f"Dataset rows loaded: {len(df):,}")

required_columns = [
    "Invoice",
    "InvoiceDate",
    "Customer ID",
    "Transaction_Value_Status"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Required column not found: {column}")

# ------------------------------------------------------------
# 2. FILTER VALID CUSTOMER PURCHASES
# ------------------------------------------------------------

print("\n2. FILTERING VALID CUSTOMER PURCHASES")

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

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

print(f"Valid purchase records: {len(purchase_data):,}")
print(
    "Unique customers:",
    f"{purchase_data['Customer ID'].nunique():,}"
)

# ------------------------------------------------------------
# 3. CREATE PURCHASE MONTH
# ------------------------------------------------------------

print("\n3. CREATING PURCHASE MONTH")

purchase_data["Invoice_Month"] = (
    purchase_data["InvoiceDate"].dt.to_period("M")
)

# Count each customer-invoice combination only once.

customer_invoices = purchase_data[
    ["Customer ID", "Invoice", "Invoice_Month"]
].drop_duplicates()

print(
    "Distinct customer-invoice combinations:",
    f"{len(customer_invoices):,}"
)

# ------------------------------------------------------------
# 4. IDENTIFY FIRST PURCHASE MONTH
# ------------------------------------------------------------

print("\n4. IDENTIFYING CUSTOMER COHORTS")

first_purchase = (
    customer_invoices.groupby("Customer ID")["Invoice_Month"]
    .min()
    .reset_index()
)

first_purchase = first_purchase.rename(
    columns={"Invoice_Month": "Cohort_Month"}
)

customer_invoices = customer_invoices.merge(
    first_purchase,
    on="Customer ID",
    how="left",
    validate="many_to_one"
)

# ------------------------------------------------------------
# 5. CALCULATE COHORT INDEX
# ------------------------------------------------------------

print("\n5. CALCULATING COHORT INDEX")

customer_invoices["Cohort_Index"] = (
    (
        customer_invoices["Invoice_Month"].dt.year
        - customer_invoices["Cohort_Month"].dt.year
    ) * 12
    +
    (
        customer_invoices["Invoice_Month"].dt.month
        - customer_invoices["Cohort_Month"].dt.month
    )
)

# ------------------------------------------------------------
# 6. BUILD COHORT RETENTION MATRIX
# ------------------------------------------------------------

print("\n6. BUILDING COHORT RETENTION MATRIX")

cohort_data = (
    customer_invoices.groupby(
        ["Cohort_Month", "Cohort_Index"]
    )["Customer ID"]
    .nunique()
    .reset_index(name="Active_Customers")
)

cohort_counts = cohort_data.pivot(
    index="Cohort_Month",
    columns="Cohort_Index",
    values="Active_Customers"
)

# Identify the last month represented in the dataset.

max_observed_month = purchase_data["Invoice_Month"].max()

# Calculate the maximum possible cohort index.

max_cohort_index = (
    (max_observed_month.year - cohort_counts.index[0].year) * 12
    +
    (max_observed_month.month - cohort_counts.index[0].month)
)

# Ensure all cohort periods are represented.

cohort_counts = cohort_counts.reindex(
    columns=range(max_cohort_index + 1)
)

# Fill only observed periods with zero.
# Future unobserved periods remain blank.

for cohort_month in cohort_counts.index:

    observed_index = (
        (max_observed_month.year - cohort_month.year) * 12
        +
        (max_observed_month.month - cohort_month.month)
    )

    cohort_counts.loc[
        cohort_month, :observed_index
    ] = cohort_counts.loc[
        cohort_month, :observed_index
    ].fillna(0)

cohort_counts = cohort_counts.astype(float)

# ------------------------------------------------------------
# 7. CALCULATE COHORT SIZES
# ------------------------------------------------------------

print("\n7. CALCULATING COHORT SIZES")

cohort_sizes = (
    first_purchase.groupby("Cohort_Month")["Customer ID"]
    .nunique()
    .reset_index(name="Cohort_Customers")
)

cohort_sizes = cohort_sizes.sort_values("Cohort_Month")

# ------------------------------------------------------------
# 8. CALCULATE RETENTION PERCENTAGES
# ------------------------------------------------------------

print("\n8. CALCULATING CUSTOMER RETENTION PERCENTAGES")

retention = cohort_counts.div(
    cohort_counts[0],
    axis=0
) * 100

retention = retention.round(2)

# ------------------------------------------------------------
# 9. SAVE OUTPUT FILES
# ------------------------------------------------------------

print("\n9. SAVING OUTPUT FILES")

cohort_counts.to_csv(COHORT_MATRIX_FILE)
retention.to_csv(COHORT_PERCENT_FILE)
cohort_sizes.to_csv(COHORT_SIZE_FILE, index=False)

# ------------------------------------------------------------
# 10. VALIDATION
# ------------------------------------------------------------

print("\n10. VALIDATION")

# Check that each cohort's first month contains its full size.

cohort_size_lookup = cohort_sizes.set_index("Cohort_Month")[
    "Cohort_Customers"
]

first_month_reconciliation = all(
    cohort_counts.loc[month, 0] == cohort_size_lookup.loc[month]
    for month in cohort_counts.index
)

# Verify that future periods are blank.

future_periods_blank = True

for cohort_month in cohort_counts.index:

    observed_index = (
        (max_observed_month.year - cohort_month.year) * 12
        +
        (max_observed_month.month - cohort_month.month)
    )

    future_values = cohort_counts.loc[
        cohort_month, observed_index + 1:
    ]

    if future_values.notna().any():
        future_periods_blank = False
        break

# Verify that no observed retention percentage exceeds 100%.

retention_valid = (
    retention.dropna()
    .ge(0)
    .all().all()
    and
    retention.dropna()
    .le(100)
    .all().all()
)

checks = {
    "All customers have a cohort month": (
        first_purchase["Cohort_Month"].notna().all()
    ),

    "One cohort per customer": (
        first_purchase["Customer ID"].is_unique
    ),

    "No negative cohort indexes": (
        (customer_invoices["Cohort_Index"] >= 0).all()
    ),

    "Every cohort has customers": (
        (cohort_sizes["Cohort_Customers"] > 0).all()
    ),

    "Cohort month retention equals 100%": (
        np.allclose(
            retention[0].values,
            100
        )
    ),

    "Retention percentages between 0 and 100": (
        retention_valid
    ),

    "Cohort sizes reconcile": (
        cohort_sizes["Cohort_Customers"].sum()
        == first_purchase["Customer ID"].nunique()
    ),

    "First month counts match cohort sizes": (
        first_month_reconciliation
    ),

    "Future unobserved periods remain blank": (
        future_periods_blank
    ),

    "Active customer counts do not exceed cohort size": (
        all(
            cohort_counts.loc[month].dropna()
            .le(cohort_size_lookup.loc[month])
            .all()
            for month in cohort_counts.index
        )
    )
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

# ------------------------------------------------------------
# 11. DISPLAY RESULTS
# ------------------------------------------------------------

print("\nCOHORT CUSTOMER SIZES")
print("-" * 75)

cohort_display = cohort_sizes.copy()
cohort_display["Cohort_Month"] = (
    cohort_display["Cohort_Month"].astype(str)
)

print(cohort_display.to_string(index=False))

print("\nCOHORT RETENTION COUNT MATRIX")
print("-" * 75)

count_display = cohort_counts.copy()
count_display.index = count_display.index.astype(str)

print(count_display.to_string())

print("\nCOHORT RETENTION PERCENTAGE MATRIX")
print("-" * 75)

retention_display = retention.copy()
retention_display.index = retention_display.index.astype(str)

print(retention_display.to_string())

# ------------------------------------------------------------
# 12. GENERATE REPORT
# ------------------------------------------------------------

print("\n12. GENERATING COHORT REPORT")

total_customers = first_purchase["Customer ID"].nunique()
total_cohorts = len(cohort_sizes)

with open(
    COHORT_REPORT_FILE,
    "w",
    encoding="utf-8"
) as file:

    file.write("CUSTOMER COHORT ANALYSIS REPORT\n")
    file.write("=" * 75 + "\n\n")

    file.write(f"Total Cohorts: {total_cohorts:,}\n")
    file.write(f"Total Customers: {total_customers:,}\n")
    file.write(
        f"Valid Purchase Records: {len(purchase_data):,}\n"
    )
    file.write(
        f"Distinct Customer-Invoice Combinations: "
        f"{len(customer_invoices):,}\n\n"
    )

    file.write("COHORT METHODOLOGY\n")
    file.write("-" * 75 + "\n")
    file.write(
        "Customers are assigned to the month of their first "
        "valid positive-value purchase.\n"
    )
    file.write(
        "Only known customer IDs, valid invoices, valid dates, "
        "and Standard_Positive_Value transactions are included.\n"
    )
    file.write(
        "Each customer-invoice combination is counted once.\n"
    )
    file.write(
        "Cohort Index 0 represents the first purchase month.\n"
    )
    file.write(
        "Retention percentage = active customers in a period "
        "/ original cohort size * 100.\n\n"
    )

    file.write("COHORT CUSTOMER SIZES\n")
    file.write("-" * 75 + "\n")
    file.write(cohort_sizes.to_string(index=False))
    file.write("\n\n")

    file.write("RETENTION COUNT MATRIX\n")
    file.write("-" * 75 + "\n")
    file.write(cohort_counts.to_string())
    file.write("\n\n")

    file.write("RETENTION PERCENTAGE MATRIX\n")
    file.write("-" * 75 + "\n")
    file.write(retention.to_string())
    file.write("\n\n")

    file.write("VALIDATION RESULTS\n")
    file.write("-" * 75 + "\n")

    for name, result in checks.items():
        file.write(
            f"{'PASS' if result else 'FAIL'}: {name}\n"
        )

    file.write("\nIMPORTANT INTERPRETATION NOTES\n")
    file.write("-" * 75 + "\n")
    file.write(
        "The dataset ends on 2011-12-09. Future periods "
        "outside the observation window are left blank.\n"
    )
    file.write(
        "A zero represents an observed month with no returning "
        "customers; a blank represents an unobserved future month.\n"
    )
    file.write(
        "Cohort retention measures repeat purchasing, not "
        "proof of customer satisfaction or future retention.\n"
    )
    file.write(
        "Historical cohort results should not be interpreted "
        "as current customer behaviour.\n"
    )

print("\nREPORT SAVED:")
print(COHORT_REPORT_FILE)

print("\nOUTPUT FILES")
print("-" * 75)
print(COHORT_MATRIX_FILE)
print(COHORT_PERCENT_FILE)
print(COHORT_SIZE_FILE)
print(COHORT_REPORT_FILE)

print("\nCUSTOMER COHORT ANALYSIS COMPLETED.")
print("=" * 75)

if not all(checks.values()):
    raise ValueError(
        "One or more validation checks failed. "
        "Review the results before proceeding."
    )