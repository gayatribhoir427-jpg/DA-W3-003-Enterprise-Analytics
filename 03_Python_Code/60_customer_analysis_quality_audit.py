
from pathlib import Path
import pandas as pd

# ============================================================
# CUSTOMER ANALYSIS - CONSOLIDATED QUALITY AUDIT
# Project: DA-W3-003 Enterprise Analytics
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

REPORT_FILE = DATA_DIR / "customer_analysis_quality_audit_report.txt"
CHECKS_FILE = DATA_DIR / "customer_analysis_quality_audit_checks.csv"
METRICS_FILE = DATA_DIR / "customer_analysis_quality_audit_metrics.csv"

checks = []
metrics = []


def load_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {filename}")

    return pd.read_csv(path)


def add_check(name, passed, details):
    checks.append({
        "Check": name,
        "Status": "PASS" if passed else "REVIEW",
        "Details": str(details)
    })


def add_metric(name, value, source):
    metrics.append({
        "Metric": name,
        "Value": value,
        "Source": source
    })


def numeric_total(df, column):
    return pd.to_numeric(df[column], errors="coerce").fillna(0).sum()


def compare_values(value1, value2, tolerance=0.05):
    return abs(float(value1) - float(value2)) <= tolerance


def compare_customer_ids(df1, df2, name):
    ids1 = set(df1["Customer ID"].dropna())
    ids2 = set(df2["Customer ID"].dropna())

    add_check(
        name,
        ids1 == ids2,
        f"First dataset: {len(ids1):,} IDs; "
        f"Second dataset: {len(ids2):,} IDs; "
        f"Only in first: {len(ids1 - ids2):,}; "
        f"Only in second: {len(ids2 - ids1):,}"
    )


def main():

    print("\n" + "=" * 75)
    print("CONSOLIDATED CUSTOMER ANALYSIS QUALITY AUDIT")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. LOAD IMPORTANT CUSTOMER DATASETS
    # --------------------------------------------------------

    print("\n1. LOADING CUSTOMER ANALYSIS DATASETS")
    print("-" * 75)

    transaction = load_csv("customer_transaction_summary.csv")
    revenue = load_csv("customer_revenue_ranking.csv")
    value = load_csv("customer_value_segmentation.csv")
    repeat = load_csv("repeat_customer_segmentation.csv")
    frequency = load_csv("customer_purchase_frequency_segmentation.csv")

    order_details = load_csv("customer_order_value_details.csv")
    order_summary = load_csv("customer_order_value_summary.csv")

    retention = load_csv("customer_retention_risk_details.csv")
    retention_summary = load_csv("customer_retention_status_summary.csv")
    retention_value = load_csv("customer_retention_value_analysis.csv")
    churn = load_csv("customer_potential_churn_risk.csv")

    cancellation = load_csv("customer_cancellation_summary.csv")
    rfm = load_csv("customer_rfm_segmentation.csv")
    rfm_summary = load_csv("rfm_segment_summary.csv")

    cohort_sizes = load_csv("customer_cohort_sizes.csv")
    geography = load_csv("customer_country_analysis.csv")
    geographic_summary = load_csv("customer_geographic_summary.csv")

    datasets = {
        "Transaction Summary": transaction,
        "Revenue Ranking": revenue,
        "Value Segmentation": value,
        "Repeat Segmentation": repeat,
        "Purchase Frequency": frequency,
        "Order Summary": order_summary,
        "Retention Details": retention,
        "RFM Segmentation": rfm
    }

    for name, df in datasets.items():
        print(f"{name}: {len(df):,} rows")

    # --------------------------------------------------------
    # 2. CUSTOMER COUNT AND DUPLICATE VALIDATION
    # --------------------------------------------------------

    print("\n2. CUSTOMER COUNT AND DUPLICATE VALIDATION")
    print("-" * 75)

    for name, df in datasets.items():

        unique_count = df["Customer ID"].nunique()
        duplicate_count = df["Customer ID"].duplicated().sum()
        missing_count = df["Customer ID"].isna().sum()

        add_check(
            f"{name} has unique customer records",
            duplicate_count == 0 and missing_count == 0,
            f"Rows: {len(df):,}; Unique IDs: {unique_count:,}; "
            f"Duplicates: {duplicate_count:,}; Missing IDs: {missing_count:,}"
        )

        add_metric(
            f"{name} customer count",
            unique_count,
            name
        )

    add_check(
        "Core customer datasets have matching customer populations",
        all(
            transaction["Customer ID"].nunique()
            == df["Customer ID"].nunique()
            for df in [revenue, value, repeat, frequency]
        ),
        "Compared transaction, revenue, value, repeat and frequency datasets."
    )

    compare_customer_ids(
        transaction,
        revenue,
        "Transaction summary vs revenue ranking customer IDs"
    )

    compare_customer_ids(
        transaction,
        value,
        "Transaction summary vs value segmentation customer IDs"
    )

    compare_customer_ids(
        transaction,
        repeat,
        "Transaction summary vs repeat segmentation customer IDs"
    )

    compare_customer_ids(
        transaction,
        frequency,
        "Transaction summary vs purchase frequency customer IDs"
    )

    # --------------------------------------------------------
    # 3. CUSTOMER POSITIVE SALES RECONCILIATION
    # --------------------------------------------------------

    print("\n3. CUSTOMER POSITIVE SALES RECONCILIATION")
    print("-" * 75)

    sales_sources = {
        "Transaction Summary": numeric_total(
            transaction, "Positive_Sales_Value"
        ),
        "Revenue Ranking": numeric_total(
            revenue, "Positive_Sales_Value"
        ),
        "Value Segmentation": numeric_total(
            value, "Positive_Sales_Value"
        ),
        "Repeat Segmentation": numeric_total(
            repeat, "Positive_Sales_Value"
        ),
        "Purchase Frequency": numeric_total(
            frequency, "Positive_Sales_Value"
        )
    }

    for name, total in sales_sources.items():
        print(f"{name}: £{total:,.2f}")
        add_metric(f"{name} positive sales", round(total, 2), name)

    reference_sales = sales_sources["Transaction Summary"]

    for name, total in sales_sources.items():
        add_check(
            f"{name} positive sales reconcile with transaction summary",
            compare_values(reference_sales, total),
            f"Difference: £{total - reference_sales:,.2f}"
        )

    # --------------------------------------------------------
    # 4. ORDER VALUE RECONCILIATION
    # --------------------------------------------------------

    print("\n4. ORDER VALUE RECONCILIATION")
    print("-" * 75)

    order_detail_sales = numeric_total(order_details, "Order_Value")
    order_summary_sales = numeric_total(order_summary, "Total_Order_Value")
    retention_sales = numeric_total(retention, "Total_Positive_Sales")

    print(f"Order details total: £{order_detail_sales:,.2f}")
    print(f"Order summary total: £{order_summary_sales:,.2f}")
    print(f"Retention details total: £{retention_sales:,.2f}")

    add_check(
        "Order details vs order summary sales",
        compare_values(order_detail_sales, order_summary_sales),
        f"Difference: £{order_detail_sales - order_summary_sales:,.2f}"
    )

    add_check(
        "Order details vs retention details sales",
        compare_values(order_detail_sales, retention_sales),
        f"Difference: £{order_detail_sales - retention_sales:,.2f}"
    )

    add_metric(
        "Order details positive sales",
        round(order_detail_sales, 2),
        "Customer order value details"
    )

    add_metric(
        "Retention details positive sales",
        round(retention_sales, 2),
        "Customer retention risk details"
    )

    # --------------------------------------------------------
    # 5. RETENTION STATUS VALIDATION
    # --------------------------------------------------------

    print("\n5. RETENTION STATUS VALIDATION")
    print("-" * 75)

    detail_counts = (
        retention["Retention_Status"]
        .value_counts()
        .sort_index()
    )

    summary_counts = (
        retention_summary.set_index("Retention_Status")["Total_Customers"]
        .sort_index()
    )

    count_match = detail_counts.equals(summary_counts)

    add_check(
        "Retention status customer counts match detailed records",
        count_match,
        f"Detailed customers: {len(retention):,}; "
        f"Summary customers: {int(summary_counts.sum()):,}"
    )

    detail_sales_by_status = (
        retention.groupby("Retention_Status")["Total_Positive_Sales"]
        .sum()
        .sort_index()
    )

    summary_sales_by_status = (
        retention_summary.set_index("Retention_Status")["Total_Positive_Sales"]
        .sort_index()
    )

    all_statuses = detail_sales_by_status.index.union(
        summary_sales_by_status.index
    )

    status_sales_match = all(
        compare_values(
            detail_sales_by_status.get(status, 0),
            summary_sales_by_status.get(status, 0)
        )
        for status in all_statuses
    )

    add_check(
        "Retention status sales match detailed records",
        status_sales_match,
        "Compared positive sales for every retention status."
    )

    # Retention value analysis comparison
    value_sales_by_status = (
        retention_value.set_index("Retention_Status")["Total_Customer_Sales"]
    )

    value_count_by_status = (
        retention_value.set_index("Retention_Status")["Total_Customers"]
    )

    value_statuses = detail_counts.index.union(value_count_by_status.index)

    value_analysis_match = all(
        int(detail_counts.get(status, 0))
        == int(value_count_by_status.get(status, 0))
        and compare_values(
            detail_sales_by_status.get(status, 0),
            value_sales_by_status.get(status, 0)
        )
        for status in value_statuses
    )

    add_check(
        "Retention value analysis matches retention details",
        value_analysis_match,
        "Compared customer counts and sales by retention status."
    )

    # --------------------------------------------------------
    # 6. CHURN RISK CUSTOMER VALIDATION
    # --------------------------------------------------------

    print("\n6. POTENTIAL CHURN RISK VALIDATION")
    print("-" * 75)

    expected_risk = retention[
        retention["Retention_Status"].isin(["At Risk", "High Risk"])
    ].copy()

    expected_risk_ids = set(expected_risk["Customer ID"])
    actual_risk_ids = set(churn["Customer ID"])

    add_check(
        "Potential churn file contains exactly At Risk and High Risk customers",
        expected_risk_ids == actual_risk_ids,
        f"Expected: {len(expected_risk_ids):,}; "
        f"Actual: {len(actual_risk_ids):,}; "
        f"Missing: {len(expected_risk_ids - actual_risk_ids):,}; "
        f"Unexpected: {len(actual_risk_ids - expected_risk_ids):,}"
    )

    add_check(
        "Potential churn file contains no duplicate customers",
        churn["Customer ID"].duplicated().sum() == 0,
        f"Duplicate rows: {churn['Customer ID'].duplicated().sum():,}"
    )

    add_check(
        "Potential churn file contains only At Risk and High Risk statuses",
        set(churn["Retention_Status"].dropna()).issubset(
            {"At Risk", "High Risk"}
        ),
        f"Statuses: {sorted(churn['Retention_Status'].dropna().unique())}"
    )

    cadence = pd.to_numeric(
        retention["Expected_Purchase_Interval_Days"],
        errors="coerce"
    )

    valid_cadence = cadence.dropna()

    add_check(
        "Expected purchase intervals are positive",
        (valid_cadence > 0).all(),
        f"Valid cadence records: {len(valid_cadence):,}; "
        f"Minimum interval: {valid_cadence.min() if len(valid_cadence) else 'N/A'}"
    )

    # --------------------------------------------------------
    # 7. CUSTOMER PURCHASE FREQUENCY VALIDATION
    # --------------------------------------------------------

    print("\n7. PURCHASE FREQUENCY VALIDATION")
    print("-" * 75)

    frequency_summary = load_csv("customer_purchase_frequency_summary.csv")

    add_check(
        "Purchase frequency summary customer count matches detail",
        int(frequency_summary["Total_Customers"].sum())
        == frequency["Customer ID"].nunique(),
        f"Summary: {int(frequency_summary['Total_Customers'].sum()):,}; "
        f"Detail: {frequency['Customer ID'].nunique():,}"
    )

    add_check(
        "Purchase frequency summary sales match detail",
        compare_values(
            numeric_total(frequency_summary, "Total_Positive_Sales"),
            numeric_total(frequency, "Positive_Sales_Value")
        ),
        f"Difference: £{numeric_total(frequency_summary, 'Total_Positive_Sales') - numeric_total(frequency, 'Positive_Sales_Value'):,.2f}"
    )

    # --------------------------------------------------------
    # 8. RFM SEGMENT VALIDATION
    # --------------------------------------------------------

    print("\n8. RFM SEGMENT VALIDATION")
    print("-" * 75)

    add_check(
        "RFM segment summary customer count matches detail",
        int(rfm_summary["Total_Customers"].sum())
        == rfm["Customer ID"].nunique(),
        f"Summary: {int(rfm_summary['Total_Customers'].sum()):,}; "
        f"Detail: {rfm['Customer ID'].nunique():,}"
    )

    add_check(
        "RFM scores are within expected range",
        rfm[["R_Score", "F_Score", "M_Score"]]
        .apply(lambda col: col.between(1, 5).all()).all(),
        "R, F and M scores should each be between 1 and 5."
    )

    # --------------------------------------------------------
    # 9. COHORT AND GEOGRAPHIC VALIDATION
    # --------------------------------------------------------

    print("\n9. COHORT AND GEOGRAPHIC VALIDATION")
    print("-" * 75)

    cohort_customer_count = int(cohort_sizes["Cohort_Customers"].sum())

    add_check(
        "Cohort sizes match qualifying customer population",
        cohort_customer_count == retention["Customer ID"].nunique(),
        f"Cohort customers: {cohort_customer_count:,}; "
        f"Retention customers: {retention['Customer ID'].nunique():,}"
    )

    country_sales = numeric_total(
        geography, "Positive_Sales_Value"
    )

    add_metric(
        "Customer-country positive sales",
        round(country_sales, 2),
        "Customer country analysis"
    )

    add_check(
        "Geographic summary sales match customer-country details",
        compare_values(
            country_sales,
            numeric_total(geographic_summary, "Positive_Sales_Value")
        ),
        f"Difference: £{country_sales - numeric_total(geographic_summary, 'Positive_Sales_Value'):,.2f}"
    )

    # --------------------------------------------------------
    # 10. CANCELLATION DATA VALIDATION
    # --------------------------------------------------------

    print("\n10. CANCELLATION DATA VALIDATION")
    print("-" * 75)

    cancellation_ids = set(cancellation["Customer ID"].dropna())

    comparison = load_csv(
        "customer_cancellation_to_sales_comparison.csv"
    )

    comparison_ids = set(comparison["Customer ID"].dropna())

    add_check(
        "Cancellation summary customers exist in cancellation comparison",
        cancellation_ids.issubset(comparison_ids),
        f"Cancellation customers: {len(cancellation_ids):,}; "
        f"Comparison customers: {len(comparison_ids):,}; "
        f"Missing: {len(cancellation_ids - comparison_ids):,}"
    )

    add_check(
        "Cancellation absolute values are non-negative",
        (pd.to_numeric(
            cancellation["Cancellation_Value_Absolute"],
            errors="coerce"
        ).dropna() >= 0).all(),
        "Checked cancellation absolute value column."
    )

    # --------------------------------------------------------
    # 11. FINAL REPORT
    # --------------------------------------------------------

    checks_df = pd.DataFrame(checks)
    metrics_df = pd.DataFrame(metrics)

    checks_df.to_csv(CHECKS_FILE, index=False)
    metrics_df.to_csv(METRICS_FILE, index=False)

    passed = int((checks_df["Status"] == "PASS").sum())
    review = int((checks_df["Status"] == "REVIEW").sum())
    total_checks = len(checks_df)

    report = []

    report.append("=" * 75)
    report.append("CONSOLIDATED CUSTOMER ANALYSIS QUALITY AUDIT")
    report.append("DA-W3-003 - ENTERPRISE ANALYTICS")
    report.append("=" * 75)

    report.append(f"\nTotal checks: {total_checks}")
    report.append(f"Passed: {passed}")
    report.append(f"Review required: {review}")

    report.append("\n" + "=" * 75)
    report.append("AUDIT CHECK DETAILS")
    report.append("=" * 75)

    for _, row in checks_df.iterrows():
        report.append(
            f"\n[{row['Status']}] {row['Check']}\n"
            f"       {row['Details']}"
        )

    report.append("\n" + "=" * 75)
    report.append("KEY CUSTOMER ANALYSIS METRICS")
    report.append("=" * 75)

    for _, row in metrics_df.iterrows():
        report.append(
            f"{row['Metric']}: {row['Value']} "
            f"({row['Source']})"
        )

    report.append("\n" + "=" * 75)

    if review == 0:
        report.append("AUDIT RESULT: ALL CHECKS PASSED")
    else:
        report.append(
            f"AUDIT RESULT: {review} CHECK(S) REQUIRE REVIEW"
        )

    report.append("=" * 75)

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n" + "=" * 75)
    print("FINAL CUSTOMER ANALYSIS AUDIT SUMMARY")
    print("=" * 75)

    print(f"Total checks: {total_checks}")
    print(f"Passed: {passed}")
    print(f"Review required: {review}")

    print("\nCHECK RESULTS:")
    print(checks_df[["Status", "Check"]].to_string(index=False))

    print("\nGENERATED FILES:")
    print(REPORT_FILE)
    print(CHECKS_FILE)
    print(METRICS_FILE)

    print("\nCUSTOMER ANALYSIS QUALITY AUDIT COMPLETED")


if __name__ == "__main__":
    main()
