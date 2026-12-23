
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CUSTOMER GEOGRAPHIC DISTRIBUTION & VALUE ANALYSIS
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

COUNTRY_SUMMARY_FILE = (
    OUTPUT_DIR / "customer_geographic_summary.csv"
)

CUSTOMER_COUNTRY_FILE = (
    OUTPUT_DIR / "customer_country_analysis.csv"
)

TOP_COUNTRIES_FILE = (
    OUTPUT_DIR / "top_20_countries_by_customer_sales.csv"
)

REPORT_FILE = (
    OUTPUT_DIR / "customer_geographic_analysis_report.txt"
)

print("\nCUSTOMER GEOGRAPHIC DISTRIBUTION & VALUE ANALYSIS")
print("=" * 75)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(INPUT_FILE, low_memory=False)

required_columns = [
    "Customer ID",
    "Invoice",
    "InvoiceDate",
    "Country",
    "Line_Amount",
    "Transaction_Value_Status"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Required column not found: {column}")

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"],
    errors="coerce"
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    errors="coerce"
)

df["Line_Amount"] = pd.to_numeric(
    df["Line_Amount"],
    errors="coerce"
)

df["Country"] = (
    df["Country"]
    .astype("string")
    .str.strip()
)

print(f"Dataset rows loaded: {len(df):,}")

# ------------------------------------------------------------
# 2. FILTER VALID CUSTOMER-LINKED POSITIVE SALES
# ------------------------------------------------------------

print("\n2. FILTERING CUSTOMER-LINKED POSITIVE SALES")

customer_sales = df[
    (df["Customer ID"].notna())
    & (df["Invoice"].notna())
    & (df["InvoiceDate"].notna())
    & (df["Country"].notna())
    & (df["Country"] != "")
    & (
        df["Transaction_Value_Status"]
        == "Standard_Positive_Value"
    )
].copy()

customer_sales["Customer ID"] = (
    customer_sales["Customer ID"].astype("int64")
)

print(f"Valid customer sales records: {len(customer_sales):,}")
print(
    "Unique customers:",
    f"{customer_sales['Customer ID'].nunique():,}"
)
print(
    "Countries represented:",
    f"{customer_sales['Country'].nunique():,}"
)

# ------------------------------------------------------------
# 3. CREATE CUSTOMER-COUNTRY SUMMARY
# ------------------------------------------------------------

print("\n3. CREATING CUSTOMER-COUNTRY SUMMARY")

# One row per customer-country combination.
# This identifies customers who appear in more than one country.

customer_country = (
    customer_sales.groupby(
        ["Customer ID", "Country"]
    )
    .agg(
        Positive_Sales_Value=("Line_Amount", "sum"),
        Unique_Invoices=("Invoice", "nunique"),
        Purchase_Records=("Invoice", "size"),
        First_Purchase_Date=("InvoiceDate", "min"),
        Last_Purchase_Date=("InvoiceDate", "max")
    )
    .reset_index()
)

customer_country["Positive_Sales_Value"] = (
    customer_country["Positive_Sales_Value"].round(2)
)

print(
    "Customer-country combinations:",
    f"{len(customer_country):,}"
)

# ------------------------------------------------------------
# 4. COUNTRY-LEVEL GEOGRAPHIC SUMMARY
# ------------------------------------------------------------

print("\n4. CALCULATING COUNTRY-LEVEL PERFORMANCE")

country_summary = (
    customer_country.groupby("Country")
    .agg(
        Unique_Customers=("Customer ID", "nunique"),
        Customer_Country_Combinations=("Customer ID", "count"),
        Total_Invoices=("Unique_Invoices", "sum"),
        Total_Purchase_Records=("Purchase_Records", "sum"),
        Positive_Sales_Value=("Positive_Sales_Value", "sum")
    )
    .reset_index()
)

country_summary["Average_Sales_Per_Customer"] = (
    country_summary["Positive_Sales_Value"]
    / country_summary["Unique_Customers"]
)

country_summary["Average_Invoices_Per_Customer"] = (
    country_summary["Total_Invoices"]
    / country_summary["Unique_Customers"]
)

total_customer_sales = customer_country[
    "Positive_Sales_Value"
].sum()

country_summary["Sales_Contribution_Percent"] = (
    country_summary["Positive_Sales_Value"]
    / total_customer_sales
    * 100
)

country_summary["Customer_Contribution_Percent"] = (
    country_summary["Unique_Customers"]
    / customer_country["Customer ID"].nunique()
    * 100
)

country_summary = country_summary.sort_values(
    "Positive_Sales_Value",
    ascending=False
).reset_index(drop=True)

numeric_columns = [
    "Positive_Sales_Value",
    "Average_Sales_Per_Customer",
    "Average_Invoices_Per_Customer",
    "Sales_Contribution_Percent",
    "Customer_Contribution_Percent"
]

country_summary[numeric_columns] = (
    country_summary[numeric_columns].round(2)
)

# ------------------------------------------------------------
# 5. RANK COUNTRIES
# ------------------------------------------------------------

print("\n5. RANKING COUNTRIES")

country_summary["Sales_Rank"] = (
    country_summary["Positive_Sales_Value"]
    .rank(method="min", ascending=False)
    .astype(int)
)

country_summary["Customer_Count_Rank"] = (
    country_summary["Unique_Customers"]
    .rank(method="min", ascending=False)
    .astype(int)
)

country_summary["Average_Customer_Value_Rank"] = (
    country_summary["Average_Sales_Per_Customer"]
    .rank(method="min", ascending=False)
    .astype(int)
)

# ------------------------------------------------------------
# 6. IDENTIFY MULTI-COUNTRY CUSTOMERS
# ------------------------------------------------------------

print("\n6. INVESTIGATING CUSTOMER COUNTRY DISTRIBUTION")

customer_country_counts = (
    customer_country.groupby("Customer ID")["Country"]
    .nunique()
)

multi_country_customers = customer_country_counts[
    customer_country_counts > 1
]

print(
    "Customers appearing in multiple countries:",
    f"{len(multi_country_customers):,}"
)

print(
    "Customers appearing in one country:",
    f"{(customer_country_counts == 1).sum():,}"
)

# ------------------------------------------------------------
# 7. IDENTIFY TOP 20 COUNTRIES
# ------------------------------------------------------------

print("\n7. TOP 20 COUNTRIES BY CUSTOMER-LINKED SALES")

top_20_countries = country_summary.head(20).copy()

display_columns = [
    "Country",
    "Unique_Customers",
    "Total_Invoices",
    "Positive_Sales_Value",
    "Average_Sales_Per_Customer",
    "Sales_Contribution_Percent",
    "Sales_Rank"
]

print(
    top_20_countries[display_columns].to_string(
        index=False
    )
)

# ------------------------------------------------------------
# 8. IDENTIFY TOP COUNTRIES BY CUSTOMER COUNT
# ------------------------------------------------------------

print("\n8. TOP 10 COUNTRIES BY CUSTOMER COUNT")

top_customer_countries = (
    country_summary.sort_values(
        "Unique_Customers",
        ascending=False
    ).head(10)
)

print(
    top_customer_countries[
        [
            "Country",
            "Unique_Customers",
            "Positive_Sales_Value",
            "Customer_Count_Rank"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 9. IDENTIFY TOP COUNTRIES BY AVERAGE CUSTOMER VALUE
# ------------------------------------------------------------

print("\n9. TOP 10 COUNTRIES BY AVERAGE CUSTOMER VALUE")

# Exclude countries with fewer than 10 customers
# to avoid highlighting very small customer samples.

eligible_countries = country_summary[
    country_summary["Unique_Customers"] >= 10
].copy()

top_value_countries = eligible_countries.sort_values(
    "Average_Sales_Per_Customer",
    ascending=False
).head(10)

print(
    top_value_countries[
        [
            "Country",
            "Unique_Customers",
            "Positive_Sales_Value",
            "Average_Sales_Per_Customer"
        ]
    ].to_string(index=False)
)

# ------------------------------------------------------------
# 10. SAVE OUTPUT FILES
# ------------------------------------------------------------

print("\n10. SAVING OUTPUT FILES")

country_summary.to_csv(
    COUNTRY_SUMMARY_FILE,
    index=False
)

customer_country.to_csv(
    CUSTOMER_COUNTRY_FILE,
    index=False
)

top_20_countries.to_csv(
    TOP_COUNTRIES_FILE,
    index=False
)

# ------------------------------------------------------------
# 11. VALIDATION
# ------------------------------------------------------------

print("\n11. VALIDATION")

customer_linked_sales_total = customer_sales[
    "Line_Amount"
].sum()

country_sales_total = country_summary[
    "Positive_Sales_Value"
].sum()

country_invoice_total = country_summary[
    "Total_Invoices"
].sum()

customer_invoice_total = customer_country[
    "Unique_Invoices"
].sum()

checks = {
    "No missing customer IDs": (
        customer_country["Customer ID"].notna().all()
    ),

    "No missing country values": (
        customer_country["Country"].notna().all()
        and (customer_country["Country"] != "").all()
    ),

    "Customer-country combinations are unique": (
        ~customer_country.duplicated(
            ["Customer ID", "Country"]
        ).any()
    ),

    "Country sales reconcile with customer-country sales": (
        np.isclose(
            country_sales_total,
            total_customer_sales,
            atol=0.01
        )
    ),

    "Customer-country sales reconcile with filtered records": (
        np.isclose(
            total_customer_sales,
            customer_linked_sales_total,
            atol=0.01
        )
    ),

    "Country invoice totals reconcile": (
        country_invoice_total == customer_invoice_total
    ),

    "Country customer counts are positive": (
        (country_summary["Unique_Customers"] > 0).all()
    ),

    "Sales contribution totals approximately 100 percent": (
        np.isclose(
            country_summary[
                "Sales_Contribution_Percent"
            ].sum(),
            100,
            atol=0.02
        )
    ),

    "No negative positive-sales country totals": (
        (country_summary["Positive_Sales_Value"] >= 0).all()
    ),

    "Top 20 output contains no more than 20 countries": (
        len(top_20_countries) <= 20
    )
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

# ------------------------------------------------------------
# 12. GENERATE REPORT
# ------------------------------------------------------------

print("\n12. GENERATING ANALYSIS REPORT")

with open(REPORT_FILE, "w", encoding="utf-8") as file:

    file.write(
        "CUSTOMER GEOGRAPHIC DISTRIBUTION & VALUE ANALYSIS\n"
    )
    file.write("=" * 75 + "\n\n")

    file.write("OVERALL METRICS\n")
    file.write("-" * 75 + "\n")

    file.write(
        f"Valid Customer Sales Records: "
        f"{len(customer_sales):,}\n"
    )

    file.write(
        f"Unique Customers: "
        f"{customer_country['Customer ID'].nunique():,}\n"
    )

    file.write(
        f"Countries Represented: "
        f"{country_summary['Country'].nunique():,}\n"
    )

    file.write(
        f"Customer-Linked Positive Sales: "
        f"{customer_linked_sales_total:,.2f}\n"
    )

    file.write(
        f"Customers Appearing in Multiple Countries: "
        f"{len(multi_country_customers):,}\n\n"
    )

    file.write("TOP 20 COUNTRIES BY CUSTOMER-LINKED SALES\n")
    file.write("-" * 75 + "\n")
    file.write(
        top_20_countries[display_columns].to_string(
            index=False
        )
    )

    file.write("\n\nTOP 10 COUNTRIES BY CUSTOMER COUNT\n")
    file.write("-" * 75 + "\n")
    file.write(
        top_customer_countries[
            [
                "Country",
                "Unique_Customers",
                "Positive_Sales_Value"
            ]
        ].to_string(index=False)
    )

    file.write("\n\nTOP 10 COUNTRIES BY AVERAGE CUSTOMER VALUE\n")
    file.write("-" * 75 + "\n")
    file.write(
        top_value_countries[
            [
                "Country",
                "Unique_Customers",
                "Positive_Sales_Value",
                "Average_Sales_Per_Customer"
            ]
        ].to_string(index=False)
    )

    file.write("\n\nCOMPLETE COUNTRY SUMMARY\n")
    file.write("-" * 75 + "\n")
    file.write(country_summary.to_string(index=False))

    file.write("\n\nVALIDATION RESULTS\n")
    file.write("-" * 75 + "\n")

    for name, result in checks.items():
        file.write(
            f"{'PASS' if result else 'FAIL'}: {name}\n"
        )

    file.write("\nMETHODOLOGY AND LIMITATIONS\n")
    file.write("-" * 75 + "\n")

    file.write(
        "Only known customer IDs, valid invoices, valid dates, "
        "valid country values, and Standard_Positive_Value "
        "transactions are included.\n"
    )

    file.write(
        "Customer-linked positive sales are calculated using "
        "Line_Amount.\n"
    )

    file.write(
        "Country-level customer counts are distinct within "
        "each country. A customer appearing in multiple countries "
        "may be counted in more than one country.\n"
    )

    file.write(
        "Average sales per customer is calculated as country "
        "positive sales divided by distinct customers in that "
        "country.\n"
    )

    file.write(
        "Average customer value rankings exclude countries "
        "with fewer than 10 customers.\n"
    )

    file.write(
        "Country is based on the transaction dataset's recorded "
        "country field and should not automatically be treated "
        "as verified customer residence.\n"
    )

    file.write(
        "The analysis is historical and does not establish "
        "current geographic demand or future sales potential.\n"
    )

# ------------------------------------------------------------
# 13. FINAL OUTPUT
# ------------------------------------------------------------

print("\nREPORT SAVED:")
print(REPORT_FILE)

print("\nOUTPUT FILES")
print("-" * 75)
print(COUNTRY_SUMMARY_FILE)
print(CUSTOMER_COUNTRY_FILE)
print(TOP_COUNTRIES_FILE)
print(REPORT_FILE)

print("\nCUSTOMER GEOGRAPHIC ANALYSIS COMPLETED.")
print("=" * 75)

if not all(checks.values()):
    raise ValueError(
        "One or more validation checks failed. "
        "Review the validation results."
    )