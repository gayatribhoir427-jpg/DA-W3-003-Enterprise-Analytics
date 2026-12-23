
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)

# ============================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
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

REFERENCE_COLUMNS = [
    "Customer ID",
    "Invoice",
    "InvoiceDate",
    "Line_Amount",
    "Transaction_Value_Status",
]

STATUS_ORDER = [
    "On Track",
    "Watch",
    "At Risk",
    "High Risk",
    "Single-Purchase Customer",
    "Insufficient Cadence History",
]

# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def print_section(title):
    print("\n" + "=" * 75)
    print(title)
    print("=" * 75)


def save_csv(dataframe, filename):
    path = OUTPUT_DIR / filename
    dataframe.to_csv(path, index=False)
    print(f"Saved: {filename} ({len(dataframe):,} rows)")


def validate(condition, message):
    if not condition:
        raise AssertionError(message)

    print(f"[PASS] {message}")


# ============================================================
# 3. LOAD BUSINESS-READY DATASET
# ============================================================

print_section("CUSTOMER RETENTION & CHURN RISK ANALYSIS")

print("\n1. LOADING BUSINESS-READY DATASET")

if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

df = pd.read_csv(DATA_FILE)

missing_columns = [
    column for column in REFERENCE_COLUMNS
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Required columns missing from dataset: {missing_columns}"
    )

print(f"Master dataset rows: {len(df):,}")

# Parse dates and numerical fields
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Line_Amount"] = pd.to_numeric(
    df["Line_Amount"],
    errors="coerce"
)

# ============================================================
# 4. FILTER VALID CUSTOMER PURCHASE RECORDS
# ============================================================

print_section("2. FILTERING VALID CUSTOMER PURCHASE RECORDS")

positive = df[
    df["Customer ID"].notna()
    & df["Invoice"].notna()
    & df["InvoiceDate"].notna()
    & df["Line_Amount"].gt(0)
    & df["Transaction_Value_Status"].eq(
        "Standard_Positive_Value"
    )
].copy()

positive["Customer ID"] = positive["Customer ID"].astype(int)

print(f"Qualifying positive sales records: {len(positive):,}")
print(
    "Unique customers:",
    f"{positive['Customer ID'].nunique():,}"
)

validate(
    not positive.empty,
    "Qualifying customer purchase dataset is not empty"
)

# Reference date is the last observed qualifying purchase date.
# Normalize to date so partial timestamps cannot distort recency.
positive["Purchase_Date"] = positive["InvoiceDate"].dt.normalize()

reference_date = positive["Purchase_Date"].max()

print(f"Reference date: {reference_date.date()}")

# ============================================================
# 5. BUILD CUSTOMER-INVOICE LEVEL DATA
# ============================================================

print_section("3. BUILDING CUSTOMER INVOICE HISTORY")

invoice_details = (
    positive.groupby(
        ["Customer ID", "Invoice"],
        as_index=False
    )
    .agg(
        Invoice_Date=("InvoiceDate", "min"),
        Purchase_Date=("Purchase_Date", "min"),
        Invoice_Value=("Line_Amount", "sum"),
        Invoice_Quantity=("Quantity", "sum")
        if "Quantity" in positive.columns
        else ("Line_Amount", "size")
    )
)

invoice_details = invoice_details.sort_values(
    ["Customer ID", "Purchase_Date", "Invoice_Date"]
)

print(f"Customer-invoice combinations: {len(invoice_details):,}")

# ============================================================
# 6. CALCULATE CUSTOMER PURCHASE CADENCE
# ============================================================

print_section("4. CALCULATING PURCHASE CADENCE")

# IMPORTANT METHODOLOGICAL CORRECTION:
# Use unique purchase dates, not invoice timestamps.
#
# Multiple invoices on one calendar date count as one
# purchase day when estimating normal purchase cadence.

customer_records = []

for customer_id, group in invoice_details.groupby("Customer ID"):

    group = group.sort_values("Purchase_Date")

    invoice_count = group["Invoice"].nunique()

    purchase_dates = (
        group["Purchase_Date"]
        .drop_duplicates()
        .sort_values()
    )

    # Intervals between distinct purchase dates, in calendar days
    intervals = (
        purchase_dates.diff()
        .dt.total_seconds()
        .div(86400)
        .dropna()
    )

    interval_count = len(intervals)

    if interval_count > 0:
        median_interval = float(intervals.median())
        average_interval = float(intervals.mean())
        minimum_interval = float(intervals.min())
        maximum_interval = float(intervals.max())
        expected_interval = median_interval
    else:
        median_interval = np.nan
        average_interval = np.nan
        minimum_interval = np.nan
        maximum_interval = np.nan
        expected_interval = np.nan

    first_purchase = group["Invoice_Date"].min()
    last_purchase = group["Invoice_Date"].max()

    first_purchase_day = purchase_dates.min()
    last_purchase_day = purchase_dates.max()

    recency_days = (
        reference_date - last_purchase_day
    ).days

    tenure_days = (
        reference_date - first_purchase_day
    ).days

    observed_lifespan = (
        last_purchase_day - first_purchase_day
    ).days

    total_sales = group["Invoice_Value"].sum()

    average_invoice_value = (
        total_sales / invoice_count
        if invoice_count > 0 else np.nan
    )

    median_invoice_value = group["Invoice_Value"].median()

    if invoice_count == 1:
        retention_status = "Single-Purchase Customer"

    elif interval_count == 0:
        retention_status = "Insufficient Cadence History"

    elif expected_interval <= 0:
        retention_status = "Insufficient Cadence History"

    else:
        cadence_multiple = recency_days / expected_interval

        if cadence_multiple <= 1:
            retention_status = "On Track"

        elif cadence_multiple <= 2:
            retention_status = "Watch"

        elif cadence_multiple <= 3:
            retention_status = "At Risk"

        else:
            retention_status = "High Risk"

    if interval_count > 0 and expected_interval > 0:
        cadence_multiple = recency_days / expected_interval
        days_overdue = max(
            recency_days - expected_interval,
            0
        )
    else:
        cadence_multiple = np.nan
        days_overdue = np.nan

    customer_records.append({
        "Customer ID": customer_id,
        "First_Purchase_Date": first_purchase,
        "Last_Purchase_Date": last_purchase,
        "Total_Positive_Invoices": invoice_count,
        "Total_Positive_Sales": total_sales,
        "Average_Invoice_Value": average_invoice_value,
        "Median_Invoice_Value": median_invoice_value,
        "Recency_Days": recency_days,
        "Customer_Tenure_Days": tenure_days,
        "Observed_Purchase_Lifespan_Days": observed_lifespan,
        "Repeat_Purchase_Events": max(invoice_count - 1, 0),
        "Median_Purchase_Interval_Days": median_interval,
        "Average_Purchase_Interval_Days": average_interval,
        "Minimum_Purchase_Interval_Days": minimum_interval,
        "Maximum_Purchase_Interval_Days": maximum_interval,
        "Expected_Purchase_Interval_Days": expected_interval,
        "Days_Overdue": days_overdue,
        "Purchase_Cadence_Multiple": cadence_multiple,
        "Retention_Status": retention_status,
    })

customer_risk = pd.DataFrame(customer_records)

customer_risk["Retention_Status"] = pd.Categorical(
    customer_risk["Retention_Status"],
    categories=STATUS_ORDER,
    ordered=True
)

customer_risk = customer_risk.sort_values(
    ["Retention_Status", "Total_Positive_Sales"],
    ascending=[True, False]
).reset_index(drop=True)

print(f"Customers analysed: {len(customer_risk):,}")

# ============================================================
# 7. CUSTOMER RETENTION STATUS SUMMARY
# ============================================================

print_section("5. CUSTOMER RETENTION STATUS SUMMARY")

summary = (
    customer_risk.groupby(
        "Retention_Status",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Total_Positive_Invoices=("Total_Positive_Invoices", "sum"),
        Total_Positive_Sales=("Total_Positive_Sales", "sum"),
        Average_Recency_Days=("Recency_Days", "mean"),
        Median_Recency_Days=("Recency_Days", "median"),
        Average_Purchase_Interval_Days=(
            "Expected_Purchase_Interval_Days",
            "mean"
        ),
        Average_Customer_Value=("Total_Positive_Sales", "mean"),
    )
    .reset_index()
)

summary["Customer_Share_Percent"] = (
    summary["Total_Customers"]
    / len(customer_risk) * 100
)

total_customer_sales = customer_risk[
    "Total_Positive_Sales"
].sum()

summary["Sales_Share_Percent"] = (
    summary["Total_Positive_Sales"]
    / total_customer_sales * 100
)

summary = summary.round(2)

print(summary.to_string(index=False))

save_csv(
    summary,
    "customer_retention_status_summary.csv"
)

# ============================================================
# 8. CUSTOMER RETENTION VALUE ANALYSIS
# ============================================================

print_section("6. CUSTOMER VALUE ANALYSIS")

value_analysis = (
    customer_risk.groupby(
        "Retention_Status",
        observed=False
    )
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Average_Customer_Sales=("Total_Positive_Sales", "mean"),
        Median_Customer_Sales=("Total_Positive_Sales", "median"),
        Total_Customer_Sales=("Total_Positive_Sales", "sum"),
    )
    .reset_index()
)

value_analysis = value_analysis.round(2)

print(value_analysis.to_string(index=False))

save_csv(
    value_analysis,
    "customer_retention_value_analysis.csv"
)

# ============================================================
# 9. POTENTIAL CHURN RISK CUSTOMERS
# ============================================================

print_section("7. IDENTIFYING POTENTIAL CHURN RISK CUSTOMERS")

potential_risk = customer_risk[
    customer_risk["Retention_Status"].isin(
        ["At Risk", "High Risk"]
    )
].copy()

potential_risk = potential_risk.sort_values(
    ["Retention_Status", "Total_Positive_Sales"],
    ascending=[True, False]
)

print(
    "Potential churn-risk customers:",
    f"{len(potential_risk):,}"
)

print(
    "Potential churn-risk customer sales:",
    f"£{potential_risk['Total_Positive_Sales'].sum():,.2f}"
)

save_csv(
    potential_risk,
    "customer_potential_churn_risk.csv"
)

# Top 20 potential risk customers by historical positive sales
top_20 = (
    potential_risk
    .sort_values(
        "Total_Positive_Sales",
        ascending=False
    )
    .head(20)
)

save_csv(
    top_20,
    "top_20_customers_potential_churn_risk.csv"
)

# ============================================================
# 10. SAVE CUSTOMER RETENTION DETAILS
# ============================================================

print_section("8. SAVING CUSTOMER RETENTION DETAILS")

customer_risk["Retention_Status"] = (
    customer_risk["Retention_Status"].astype(str)
)

save_csv(
    customer_risk,
    "customer_retention_risk_details.csv"
)

# ============================================================
# 11. VISUALIZATION 1: RETENTION STATUS DISTRIBUTION
# ============================================================

print_section("9. CREATING CUSTOMER RETENTION VISUALIZATIONS")

chart_data = summary[
    summary["Total_Customers"] > 0
].copy()

fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.bar(
    chart_data["Retention_Status"],
    chart_data["Total_Customers"]
)

ax.set_title(
    "Customer Retention Status Distribution",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Retention Status")
ax.set_ylabel("Number of Customers")
ax.tick_params(axis="x", rotation=20)

for bar in bars:
    height = bar.get_height()
    ax.annotate(
        f"{height:,.0f}",
        (bar.get_x() + bar.get_width() / 2, height),
        ha="center",
        va="bottom"
    )

ax.grid(axis="y", alpha=0.25)
fig.tight_layout()

fig.savefig(
    OUTPUT_DIR / "customer_retention_status_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Saved: customer_retention_status_distribution.png")

# ============================================================
# 12. VISUALIZATION 2: SALES CONTRIBUTION
# ============================================================

fig, ax = plt.subplots(figsize=(11, 6))

sales_data = summary[
    summary["Total_Customers"] > 0
].copy()

bars = ax.bar(
    sales_data["Retention_Status"],
    sales_data["Total_Positive_Sales"]
)

ax.set_title(
    "Customer Retention Status - Sales Contribution",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Retention Status")
ax.set_ylabel("Positive Sales Value (£)")
ax.tick_params(axis="x", rotation=20)

for bar in bars:
    height = bar.get_height()
    ax.annotate(
        f"£{height / 1000000:.2f}M",
        (bar.get_x() + bar.get_width() / 2, height),
        ha="center",
        va="bottom"
    )

ax.grid(axis="y", alpha=0.25)
fig.tight_layout()

fig.savefig(
    OUTPUT_DIR / "customer_retention_sales_contribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)

print("Saved: customer_retention_sales_contribution.png")

# ============================================================
# 13. VISUALIZATION 3: TOP 20 POTENTIAL CHURN-RISK CUSTOMERS
# ============================================================

if not top_20.empty:

    plot_data = top_20.sort_values(
        "Total_Positive_Sales",
        ascending=True
    ).copy()

    plot_data["Customer_Label"] = (
        plot_data["Customer ID"].astype(str)
    )

    fig, ax = plt.subplots(figsize=(12, 8))

    bars = ax.barh(
        plot_data["Customer_Label"],
        plot_data["Total_Positive_Sales"]
    )

    ax.set_title(
        "Top 20 Potential Churn-Risk Customers by Historical Sales",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Historical Positive Sales (£)")
    ax.set_ylabel("Customer ID")

    ax.grid(axis="x", alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "top_20_potential_churn_risk_customers.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved: top_20_potential_churn_risk_customers.png")

# ============================================================
# 14. CREATE CUSTOMER RETENTION ANALYSIS REPORT
# ============================================================

print_section("10. GENERATING CUSTOMER RETENTION REPORT")

status_counts = (
    customer_risk["Retention_Status"]
    .value_counts()
    .reindex(STATUS_ORDER, fill_value=0)
)

short_interval_count = (
    customer_risk["Expected_Purchase_Interval_Days"]
    .le(1)
    .sum()
)

high_risk_count = status_counts["High Risk"]
at_risk_count = status_counts["At Risk"]

report_lines = [
    "CUSTOMER RETENTION AND POTENTIAL CHURN RISK ANALYSIS",
    "=" * 75,
    "",
    "1. ANALYSIS SCOPE",
    f"Qualifying positive sales records: {len(positive):,}",
    f"Customer-invoice combinations: {len(invoice_details):,}",
    f"Customers analysed: {len(customer_risk):,}",
    f"Reference date: {reference_date.date()}",
    "",
    "2. PURCHASE CADENCE METHODOLOGY",
    "Purchase intervals are calculated between distinct calendar",
    "purchase dates rather than individual invoice timestamps.",
    "Multiple invoices on the same calendar date count as one",
    "purchase date for cadence estimation.",
    "Expected purchase interval is the median of the observed",
    "intervals between distinct purchase dates.",
    "",
    "3. RETENTION CLASSIFICATION",
    "On Track: Recency is at most one expected purchase interval.",
    "Watch: Recency is greater than one and at most two intervals.",
    "At Risk: Recency is greater than two and at most three intervals.",
    "High Risk: Recency is greater than three expected intervals.",
    "Single-purchase customers are kept separate.",
    "Customers without enough distinct purchase dates to calculate",
    "cadence are classified as Insufficient Cadence History.",
    "",
    "4. RETENTION STATUS RESULTS",
]

for status in STATUS_ORDER:
    report_lines.append(
        f"{status}: {status_counts[status]:,} customers"
    )

report_lines.extend([
    "",
    "5. POTENTIAL CHURN RISK",
    f"At Risk customers: {at_risk_count:,}",
    f"High Risk customers: {high_risk_count:,}",
    f"Combined potential risk customers: {len(potential_risk):,}",
    f"Potential risk customer sales: £{potential_risk['Total_Positive_Sales'].sum():,.2f}",
    "",
    "6. CADENCE QUALITY CHECK",
    f"Customers with expected intervals at or below one day: {short_interval_count:,}",
    "",
    "7. IMPORTANT DATA LIMITATIONS",
    "This analysis identifies historical behavioural risk indicators.",
    "It does not establish confirmed churn or predict future behaviour.",
    "The dataset ends on 9 December 2011, so later customer activity",
    "cannot be observed.",
    "Purchase cadence may be affected by the limited observation period",
    "and historical purchasing patterns.",
    "Same-day invoices are consolidated into one purchase date for",
    "cadence estimation, but remain separate invoices in sales totals.",
    "",
    "8. BUSINESS INTERPRETATION",
    "Customers classified as At Risk or High Risk may warrant further",
    "review based on historical purchase cadence and recency.",
    "Prioritize outreach using customer value and business context.",
    "Do not treat the classifications as confirmed churn.",
    "",
    "END OF REPORT",
])

report_path = (
    OUTPUT_DIR / "customer_retention_churn_risk_report.txt"
)

report_path.write_text(
    "\n".join(report_lines),
    encoding="utf-8"
)

print(f"Saved: {report_path.name}")

# ============================================================
# 15. VALIDATION
# ============================================================

print_section("11. FINAL VALIDATION")

checks = []

checks.append((
    len(customer_risk) == positive["Customer ID"].nunique(),
    "One customer-level record per qualifying customer"
))

checks.append((
    customer_risk["Customer ID"].is_unique,
    "No duplicate customer IDs in retention details"
))

checks.append((
    customer_risk["Total_Positive_Invoices"].gt(0).all(),
    "All analysed customers have positive invoices"
))

checks.append((
    customer_risk["Total_Positive_Sales"].gt(0).all(),
    "All analysed customers have positive sales"
))

checks.append((
    customer_risk["Recency_Days"].ge(0).all(),
    "Customer recency values are non-negative"
))

checks.append((
    customer_risk["Retention_Status"].notna().all(),
    "Every customer has a retention classification"
))

checks.append((
    set(customer_risk["Retention_Status"].astype(str)).issubset(
        set(STATUS_ORDER)
    ),
    "Retention classifications use approved categories"
))

checks.append((
    len(potential_risk) ==
    customer_risk["Retention_Status"].isin(
        ["At Risk", "High Risk"]
    ).sum(),
    "Potential risk dataset contains At Risk and High Risk customers"
))

checks.append((
    abs(
        customer_risk["Total_Positive_Sales"].sum()
        - invoice_details["Invoice_Value"].sum()
    ) < 0.01,
    "Customer sales reconcile with invoice-level sales"
))

checks.append((
    customer_risk.loc[
        customer_risk["Expected_Purchase_Interval_Days"].notna(),
        "Expected_Purchase_Interval_Days"
    ].gt(0).all(),
    "All calculated expected intervals are positive"
))

passed = 0

for condition, message in checks:
    validate(condition, message)
    passed += 1

print_section("FINAL ANALYSIS SUMMARY")

print(f"Validation checks passed: {passed}/{len(checks)}")
print(f"Customers analysed: {len(customer_risk):,}")
print(f"At Risk customers: {at_risk_count:,}")
print(f"High Risk customers: {high_risk_count:,}")
print(f"Potential churn-risk customers: {len(potential_risk):,}")
print(
    "Customer positive sales:",
    f"£{customer_risk['Total_Positive_Sales'].sum():,.2f}"
)

print("\nCUSTOMER RETENTION ANALYSIS COMPLETED")
print("All outputs saved successfully.")
