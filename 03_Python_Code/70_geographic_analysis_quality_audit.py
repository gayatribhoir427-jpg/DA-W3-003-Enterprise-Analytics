
import pandas as pd
import numpy as np
from pathlib import Path

print("\n" + "=" * 80)
print("GEOGRAPHIC ANALYSIS - CONSOLIDATED QUALITY AUDIT")
print("=" * 80)

# ---------------------------------------------------------
# 1. PATH CONFIGURATION
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

GEO_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

FILES = {
    "country_sales": GEO_DIR / "country_sales_performance_analysis.csv",
    "country_customer": GEO_DIR / "country_customer_performance_analysis.csv",
    "country_behaviour": GEO_DIR / "country_transaction_behaviour_analysis.csv",
    "country_records": GEO_DIR / "country_transaction_record_summary.csv",
    "country_values": GEO_DIR / "country_transaction_value_summary.csv",
    "market_comparison": GEO_DIR / "uk_vs_international_sales_comparison.csv",
}

# ---------------------------------------------------------
# 2. AUDIT FUNCTION
# ---------------------------------------------------------

audit_results = []

def check(name, condition, details):

    status = "PASS" if condition else "REVIEW"

    audit_results.append({
        "Check": name,
        "Status": status,
        "Details": details
    })

    print(f"{status}: {name} - {details}")


# ---------------------------------------------------------
# 3. LOAD DATASETS
# ---------------------------------------------------------

print("\n1. LOADING DATASETS")
print("-" * 80)

if not MASTER_FILE.exists():
    raise FileNotFoundError(
        f"Master dataset not found: {MASTER_FILE}"
    )

missing_files = [
    name for name, path in FILES.items()
    if not path.exists()
]

if missing_files:
    raise FileNotFoundError(
        f"Missing geographic datasets: {missing_files}"
    )

master = pd.read_csv(MASTER_FILE)

datasets = {
    name: pd.read_csv(path)
    for name, path in FILES.items()
}

print("Master Dataset:", master.shape)

for name, df in datasets.items():
    print(f"{name}: {df.shape}")


# ---------------------------------------------------------
# 4. FILE AND STRUCTURE VALIDATION
# ---------------------------------------------------------

print("\n2. FILE AND STRUCTURE VALIDATION")
print("-" * 80)

check(
    "All six geographic CSV files exist",
    all(path.exists() for path in FILES.values()),
    f"{sum(path.exists() for path in FILES.values())}/6 files found"
)

expected_countries = master["Country"].nunique()

for name in [
    "country_sales",
    "country_behaviour",
    "country_records",
    "country_values"
]:

    df = datasets[name]

    check(
        f"{name} country count",
        df["Country"].nunique() == expected_countries,
        f"{df['Country'].nunique()} countries; "
        f"expected {expected_countries}"
    )

customer_country_count = (
    datasets["country_customer"]["Country"].nunique()
)

check(
    "Customer analysis country coverage",
    customer_country_count == 41,
    f"{customer_country_count} countries; expected 41"
)


# ---------------------------------------------------------
# 5. TRANSACTION RECORD RECONCILIATION
# ---------------------------------------------------------

print("\n3. TRANSACTION RECORD RECONCILIATION")
print("-" * 80)

master_records = len(master)

country_records = (
    datasets["country_records"]["Transaction_Records"].sum()
)

check(
    "Transaction record total",
    master_records == country_records,
    f"Master={master_records:,}; "
    f"country summary={country_records:,.0f}"
)


# ---------------------------------------------------------
# 6. POSITIVE SALES RECONCILIATION
# ---------------------------------------------------------

print("\n4. POSITIVE SALES RECONCILIATION")
print("-" * 80)

master_positive = master.loc[
    master["Transaction_Value_Status"] == "Standard_Positive_Value",
    "Line_Amount"
].sum()

country_positive = (
    datasets["country_sales"]["Positive_Sales"].sum()
)

check(
    "Positive sales reconciliation",
    np.isclose(master_positive, country_positive, atol=0.01),
    f"Master=£{master_positive:,.2f}; "
    f"country=£{country_positive:,.2f}"
)


# ---------------------------------------------------------
# 7. TRANSACTION BEHAVIOUR RECONCILIATION
# ---------------------------------------------------------

print("\n5. TRANSACTION BEHAVIOUR RECONCILIATION")
print("-" * 80)

behaviour = datasets["country_behaviour"]

master_cancellation = master.loc[
    master["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value",
    "Line_Amount"
].sum()

country_cancellation = (
    behaviour["Cancellation_Indicator_Value"].sum()
)

master_bad_debt = master.loc[
    master["Transaction_Value_Status"]
    == "Bad_Debt_Adjustment_Negative_Value",
    "Line_Amount"
].sum()

country_bad_debt = (
    behaviour["Bad_Debt_Adjustment_Value"].sum()
)

master_net = master["Line_Amount"].sum()

country_net = behaviour["Net_Transaction_Value"].sum()

check(
    "Cancellation-indicator reconciliation",
    np.isclose(
        master_cancellation,
        country_cancellation,
        atol=0.01
    ),
    f"Master=£{master_cancellation:,.2f}; "
    f"country=£{country_cancellation:,.2f}"
)

check(
    "Bad debt adjustment reconciliation",
    np.isclose(
        master_bad_debt,
        country_bad_debt,
        atol=0.01
    ),
    f"Master=£{master_bad_debt:,.2f}; "
    f"country=£{country_bad_debt:,.2f}"
)

check(
    "Net transaction value reconciliation",
    np.isclose(master_net, country_net, atol=0.01),
    f"Master=£{master_net:,.2f}; "
    f"country=£{country_net:,.2f}"
)


# ---------------------------------------------------------
# 8. CUSTOMER ANALYSIS RECONCILIATION
# ---------------------------------------------------------

print("\n6. CUSTOMER ANALYSIS RECONCILIATION")
print("-" * 80)

customer_data = datasets["country_customer"]

# All known customers in master dataset.
# Customer_Analysis_Eligible is Boolean.

master_known_customers = master.loc[
    master["Customer_Analysis_Eligible"] == True,
    "Customer ID"
].nunique()

# Geographic analysis population:
# Positive sales + valid invoice + known customer.

geographic_mask = (
    (master["Transaction_Value_Status"] == "Standard_Positive_Value")
    & (master["Invoice"].notna())
    & (master["Customer ID"].notna())
)

geographic_customer_population = (
    master.loc[geographic_mask, "Customer ID"].nunique()
)

# Country-customer memberships.
customer_memberships = (
    customer_data["Unique_Customers"].sum()
)

additional_memberships = (
    customer_memberships - geographic_customer_population
)

check(
    "Distinct known customer count",
    master_known_customers == 5942,
    f"Master distinct customers={master_known_customers:,}; "
    f"expected 5,942"
)

check(
    "Geographic eligible customer population",
    geographic_customer_population == 5878,
    f"Geographic customers={geographic_customer_population:,}; "
    f"expected 5,878"
)

check(
    "Country customer membership reconciliation",
    additional_memberships == 13,
    f"Country memberships={customer_memberships:,}; "
    f"distinct geographic customers="
    f"{geographic_customer_population:,}; "
    f"additional memberships={additional_memberships:,}"
)

# Eligible records should have valid Customer IDs.

eligible_missing_ids = master.loc[
    master["Customer_Analysis_Eligible"] == True,
    "Customer ID"
].isna().sum()

check(
    "Eligible records have customer IDs",
    eligible_missing_ids == 0,
    f"Missing IDs among eligible records={eligible_missing_ids:,}"
)

print("\nCUSTOMER POPULATION DETAILS")

print(
    "All known customers:",
    f"{master_known_customers:,}"
)

print(
    "Geographic analysis customers:",
    f"{geographic_customer_population:,}"
)

print(
    "Country customer memberships:",
    f"{customer_memberships:,}"
)

print(
    "Additional country memberships:",
    f"{additional_memberships:,}"
)


# ---------------------------------------------------------
# 9. UK VS INTERNATIONAL VALIDATION
# ---------------------------------------------------------

print("\n7. UK VS INTERNATIONAL VALIDATION")
print("-" * 80)

market = datasets["market_comparison"]

market_sales = market["Positive_Sales"].sum()

market_contribution = (
    market["Sales_Contribution_Percent"].sum()
)

check(
    "UK and international sales reconciliation",
    np.isclose(market_sales, master_positive, atol=0.01),
    f"Market sales=£{market_sales:,.2f}; "
    f"master=£{master_positive:,.2f}"
)

check(
    "Market contribution totals 100%",
    np.isclose(market_contribution, 100, atol=0.01),
    f"Contribution={market_contribution:.4f}%"
)

check(
    "Market comparison contains UK and international",
    set(market["Market"]) == {
        "United Kingdom",
        "International"
    },
    f"Markets found={market['Market'].tolist()}"
)


# ---------------------------------------------------------
# 10. DUPLICATE COUNTRY VALIDATION
# ---------------------------------------------------------

print("\n8. DUPLICATE COUNTRY VALIDATION")
print("-" * 80)

for name, df in datasets.items():

    if "Country" in df.columns:

        duplicate_count = df["Country"].duplicated().sum()

        check(
            f"{name} has unique country rows",
            duplicate_count == 0,
            f"Duplicate countries={duplicate_count}"
        )


# ---------------------------------------------------------
# 11. FINAL AUDIT SUMMARY
# ---------------------------------------------------------

print("\n" + "=" * 80)
print("FINAL GEOGRAPHIC QUALITY AUDIT SUMMARY")
print("=" * 80)

audit_df = pd.DataFrame(audit_results)

passed = (audit_df["Status"] == "PASS").sum()
review = (audit_df["Status"] == "REVIEW").sum()

print(audit_df.to_string(index=False))

print("\n" + "-" * 80)

print("TOTAL CHECKS:", len(audit_df))
print("PASSED:", passed)
print("REVIEW:", review)

# ---------------------------------------------------------
# 12. SAVE AUDIT REPORT
# ---------------------------------------------------------

AUDIT_FILE = (
    GEO_DIR / "geographic_analysis_quality_audit.csv"
)

audit_df.to_csv(AUDIT_FILE, index=False)

print("\nAudit report saved:", AUDIT_FILE.name)

if review == 0:

    print("\nGEOGRAPHIC ANALYSIS QUALITY AUDIT PASSED")

else:

    print("\nGEOGRAPHIC ANALYSIS REQUIRES REVIEW")

print("=" * 80)
