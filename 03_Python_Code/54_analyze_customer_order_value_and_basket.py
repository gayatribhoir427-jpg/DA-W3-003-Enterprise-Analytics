
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# CUSTOMER ORDER VALUE & BASKET BEHAVIOUR ANALYSIS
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

ORDER_DETAIL_FILE = OUTPUT_DIR / "customer_order_value_details.csv"
CUSTOMER_SUMMARY_FILE = OUTPUT_DIR / "customer_order_value_summary.csv"
ORDER_SEGMENT_FILE = OUTPUT_DIR / "customer_order_value_segments.csv"
TOP_ORDERS_FILE = OUTPUT_DIR / "top_20_customer_orders_by_value.csv"
REPORT_FILE = OUTPUT_DIR / "customer_order_value_analysis_report.txt"

print("\nCUSTOMER ORDER VALUE & BASKET BEHAVIOUR ANALYSIS")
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
    "StockCode",
    "Quantity",
    "Price",
    "Line_Amount",
    "Transaction_Value_Status"
]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Required column not found: {column}")

df["Customer ID"] = pd.to_numeric(
    df["Customer ID"], errors="coerce"
)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

df["Line_Amount"] = pd.to_numeric(
    df["Line_Amount"], errors="coerce"
)

print(f"Dataset rows loaded: {len(df):,}")


# ------------------------------------------------------------
# 2. FILTER VALID CUSTOMER POSITIVE SALES
# ------------------------------------------------------------

print("\n2. FILTERING VALID CUSTOMER POSITIVE SALES")

sales = df[
    (df["Customer ID"].notna())
    & (df["Invoice"].notna())
    & (df["InvoiceDate"].notna())
    & (df["Quantity"] > 0)
    & (df["Line_Amount"] > 0)
    & (
        df["Transaction_Value_Status"]
        == "Standard_Positive_Value"
    )
].copy()

sales["Customer ID"] = sales["Customer ID"].astype("int64")

print(f"Valid positive sales records: {len(sales):,}")
print(f"Unique customers: {sales['Customer ID'].nunique():,}")


# ------------------------------------------------------------
# 3. CREATE ORDER-LEVEL SUMMARY
# ------------------------------------------------------------

print("\n3. CREATING ORDER-LEVEL SUMMARY")

order_data = (
    sales.groupby(
        ["Customer ID", "Invoice"],
        as_index=False
    )
    .agg(
        Order_Date=("InvoiceDate", "min"),
        Country=("Country", "first"),
        Order_Value=("Line_Amount", "sum"),
        Total_Quantity=("Quantity", "sum"),
        Line_Records=("StockCode", "size"),
        Unique_Products=("StockCode", "nunique")
    )
)

# Preserve full precision during all calculations.
# Never round Order_Value before customer aggregation.

print(f"Customer orders analysed: {len(order_data):,}")
print(
    "Customers with qualifying orders:",
    f"{order_data['Customer ID'].nunique():,}"
)


# ------------------------------------------------------------
# 4. CALCULATE ORDER-LEVEL METRICS
# ------------------------------------------------------------

print("\n4. CALCULATING ORDER-LEVEL METRICS")

order_data["Average_Value_Per_Line"] = (
    order_data["Order_Value"]
    / order_data["Line_Records"]
)

order_data["Average_Quantity_Per_Line"] = (
    order_data["Total_Quantity"]
    / order_data["Line_Records"]
)


# ------------------------------------------------------------
# 5. CUSTOMER-LEVEL ORDER VALUE SUMMARY
# ------------------------------------------------------------

print("\n5. CREATING CUSTOMER-LEVEL ORDER SUMMARY")

customer_summary = (
    order_data.groupby("Customer ID")
    .agg(
        Total_Orders=("Invoice", "nunique"),
        Total_Order_Value=("Order_Value", "sum"),
        Average_Order_Value=("Order_Value", "mean"),
        Median_Order_Value=("Order_Value", "median"),
        Minimum_Order_Value=("Order_Value", "min"),
        Maximum_Order_Value=("Order_Value", "max"),
        Total_Quantity=("Total_Quantity", "sum"),
        Average_Quantity_Per_Order=("Total_Quantity", "mean"),
        Average_Lines_Per_Order=("Line_Records", "mean"),
        Average_Products_Per_Order=("Unique_Products", "mean")
    )
    .reset_index()
)

# IMPORTANT:
# Do not round customer_summary here.
# Preserve full precision for reconciliation and CSV export.

money_columns = [
    "Total_Order_Value",
    "Average_Order_Value",
    "Median_Order_Value",
    "Minimum_Order_Value",
    "Maximum_Order_Value"
]

quantity_columns = [
    "Average_Quantity_Per_Order",
    "Average_Lines_Per_Order",
    "Average_Products_Per_Order"
]

# Create a separate presentation copy.

customer_summary_display = customer_summary.copy()

customer_summary_display[money_columns] = (
    customer_summary_display[money_columns].round(2)
)

customer_summary_display[quantity_columns] = (
    customer_summary_display[quantity_columns].round(2)
)


# ------------------------------------------------------------
# 6. OVERALL ORDER VALUE METRICS
# ------------------------------------------------------------

print("\n6. CALCULATING OVERALL ORDER VALUE METRICS")

overall_aov = order_data["Order_Value"].mean()
overall_median_order = order_data["Order_Value"].median()

overall_quantity_per_order = (
    order_data["Total_Quantity"].mean()
)

overall_lines_per_order = (
    order_data["Line_Records"].mean()
)

overall_products_per_order = (
    order_data["Unique_Products"].mean()
)

overall_metrics = {
    "Total_Orders": len(order_data),
    "Unique_Customers": order_data["Customer ID"].nunique(),
    "Total_Customer_Order_Value": order_data["Order_Value"].sum(),
    "Average_Order_Value": overall_aov,
    "Median_Order_Value": overall_median_order,
    "Minimum_Order_Value": order_data["Order_Value"].min(),
    "Maximum_Order_Value": order_data["Order_Value"].max(),
    "Average_Quantity_Per_Order": overall_quantity_per_order,
    "Average_Lines_Per_Order": overall_lines_per_order,
    "Average_Unique_Products_Per_Order": overall_products_per_order
}

for metric, value in overall_metrics.items():
    print(f"{metric}: {value:,.2f}")


# ------------------------------------------------------------
# 7. CLASSIFY ORDER VALUE SEGMENTS
# ------------------------------------------------------------

print("\n7. CLASSIFYING ORDER VALUE SEGMENTS")

bins = [-np.inf, 50, 100, 250, 500, np.inf]

labels = [
    "Below £50",
    "£50-£100",
    "£100-£250",
    "£250-£500",
    "Above £500"
]

order_data["Order_Value_Segment"] = pd.cut(
    order_data["Order_Value"],
    bins=bins,
    labels=labels,
    right=True
)

segment_summary = (
    order_data.groupby(
        "Order_Value_Segment",
        observed=False
    )
    .agg(
        Total_Orders=("Invoice", "nunique"),
        Unique_Customers=("Customer ID", "nunique"),
        Total_Order_Value=("Order_Value", "sum"),
        Average_Order_Value=("Order_Value", "mean"),
        Average_Quantity=("Total_Quantity", "mean")
    )
    .reset_index()
)

total_order_value = order_data["Order_Value"].sum()

segment_summary["Order_Share_Percent"] = (
    segment_summary["Total_Orders"]
    / len(order_data)
    * 100
)

segment_summary["Sales_Share_Percent"] = (
    segment_summary["Total_Order_Value"]
    / total_order_value
    * 100
)

segment_money_columns = [
    "Total_Order_Value",
    "Average_Order_Value",
    "Average_Quantity",
    "Order_Share_Percent",
    "Sales_Share_Percent"
]

# Keep full precision in the calculation.
# Round a separate copy for presentation and export.

segment_summary_display = segment_summary.copy()

segment_summary_display[segment_money_columns] = (
    segment_summary_display[segment_money_columns].round(2)
)

print("\nORDER VALUE SEGMENT SUMMARY")
print("-" * 75)
print(segment_summary_display.to_string(index=False))


# ------------------------------------------------------------
# 8. IDENTIFY TOP 20 CUSTOMER ORDERS
# ------------------------------------------------------------

print("\n8. IDENTIFYING TOP 20 CUSTOMER ORDERS")

top_orders = (
    order_data.sort_values(
        "Order_Value",
        ascending=False
    )
    .head(20)
    .copy()
)

print(
    top_orders[
        [
            "Customer ID",
            "Invoice",
            "Order_Date",
            "Country",
            "Order_Value",
            "Total_Quantity",
            "Unique_Products"
        ]
    ].to_string(index=False)
)


# ------------------------------------------------------------
# 9. SAVE OUTPUT FILES
# ------------------------------------------------------------

print("\n9. SAVING OUTPUT FILES")

# Order details:
# IMPORTANT: Do not round Order_Value before export.
# Full precision is required for accurate reconciliation.

order_export = order_data.copy()

# Presentation-only averages can remain rounded.

order_export["Average_Value_Per_Line"] = (
    order_export["Average_Value_Per_Line"].round(2)
)

order_export["Average_Quantity_Per_Line"] = (
    order_export["Average_Quantity_Per_Line"].round(2)
)

# Customer summary: full precision retained.

customer_summary_export = customer_summary.copy()

# Segment summary: presentation copy.

segment_export = segment_summary_display.copy()

# Top 20: presentation copy.

top_orders_export = top_orders.copy()

top_orders_export["Order_Value"] = (
    top_orders_export["Order_Value"].round(2)
)

# Export customer summary with full numerical precision.

customer_summary_export.to_csv(
    CUSTOMER_SUMMARY_FILE,
    index=False,
    float_format="%.12f"
)

# CORRECTION:
# Export full precision for Order_Value.
# This prevents the cumulative rounding difference
# previously observed in the order-detail total.

order_export.to_csv(
    ORDER_DETAIL_FILE,
    index=False,
    float_format="%.12f"
)

segment_export.to_csv(
    ORDER_SEGMENT_FILE,
    index=False
)

top_orders_export.to_csv(
    TOP_ORDERS_FILE,
    index=False
)

print("All output files saved successfully.")


# ------------------------------------------------------------
# 10. VALIDATION
# ------------------------------------------------------------

print("\n10. VALIDATION")

filtered_sales_total = sales["Line_Amount"].sum()

order_sales_total = order_data["Order_Value"].sum()

customer_sales_total = (
    customer_summary["Total_Order_Value"].sum()
)

segment_sales_total = (
    segment_summary["Total_Order_Value"].sum()
)

checks = {
    "No missing customer IDs": (
        order_data["Customer ID"].notna().all()
    ),

    "No missing invoice IDs": (
        order_data["Invoice"].notna().all()
    ),

    "Customer-invoice combinations are unique": (
        ~order_data.duplicated(
            ["Customer ID", "Invoice"]
        ).any()
    ),

    "All order values are positive": (
        (order_data["Order_Value"] > 0).all()
    ),

    "All order quantities are positive": (
        (order_data["Total_Quantity"] > 0).all()
    ),

    "Order values reconcile with filtered sales": (
        np.isclose(
            order_sales_total,
            filtered_sales_total,
            atol=0.000001
        )
    ),

    "Customer values reconcile with order values": (
        np.isclose(
            customer_sales_total,
            order_sales_total,
            atol=0.000001
        )
    ),

    "Customer summary contains unique customers": (
        customer_summary["Customer ID"].is_unique
    ),

    "Order value segments reconcile": (
        segment_summary["Total_Orders"].sum()
        == len(order_data)
    ),

    "Order value segment sales reconcile": (
        np.isclose(
            segment_sales_total,
            order_sales_total,
            atol=0.000001
        )
    ),

    "Top 20 orders are sorted by value": (
        top_orders["Order_Value"].is_monotonic_decreasing
    ),

    "Order value segments are complete": (
        order_data["Order_Value_Segment"].notna().all()
    )
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

print("\nFINANCIAL RECONCILIATION")
print("-" * 75)

print(f"Filtered sales total: £{filtered_sales_total:,.6f}")
print(f"Order sales total: £{order_sales_total:,.6f}")
print(f"Customer sales total: £{customer_sales_total:,.6f}")

print(
    "Order vs filtered sales difference: £"
    f"{order_sales_total - filtered_sales_total:.8f}"
)

print(
    "Customer vs order sales difference: £"
    f"{customer_sales_total - order_sales_total:.8f}"
)


# ------------------------------------------------------------
# 11. GENERATE REPORT
# ------------------------------------------------------------

print("\n11. GENERATING ANALYSIS REPORT")

with open(REPORT_FILE, "w", encoding="utf-8") as file:

    file.write(
        "CUSTOMER ORDER VALUE & BASKET BEHAVIOUR ANALYSIS\n"
    )
    file.write("=" * 75 + "\n\n")

    file.write("OVERALL ORDER METRICS\n")
    file.write("-" * 75 + "\n")

    for metric, value in overall_metrics.items():
        file.write(f"{metric}: {value:,.2f}\n")

    file.write("\nFINANCIAL RECONCILIATION\n")
    file.write("-" * 75 + "\n")

    file.write(
        f"Filtered sales total: £{filtered_sales_total:,.6f}\n"
    )

    file.write(
        f"Order sales total: £{order_sales_total:,.6f}\n"
    )

    file.write(
        f"Customer sales total: £{customer_sales_total:,.6f}\n"
    )

    file.write(
        "Order vs filtered sales difference: "
        f"£{order_sales_total - filtered_sales_total:.8f}\n"
    )

    file.write(
        "Customer vs order sales difference: "
        f"£{customer_sales_total - order_sales_total:.8f}\n"
    )

    file.write("\nORDER VALUE SEGMENT SUMMARY\n")
    file.write("-" * 75 + "\n")
    file.write(segment_summary_display.to_string(index=False))

    file.write("\n\nTOP 20 CUSTOMER ORDERS\n")
    file.write("-" * 75 + "\n")

    file.write(
        top_orders_export[
            [
                "Customer ID",
                "Invoice",
                "Order_Date",
                "Country",
                "Order_Value",
                "Total_Quantity",
                "Unique_Products"
            ]
        ].to_string(index=False)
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
        "Order value is calculated as the sum of positive "
        "Line_Amount values for each customer-invoice combination.\n"
    )

    file.write(
        "Full numerical precision is preserved during aggregation "
        "and in the order-detail and customer-level summary exports. "
        "Monetary values are rounded to two decimal places for "
        "presentation outputs.\n"
    )

    file.write(
        "Only Standard_Positive_Value transactions with known "
        "customers and valid invoices and dates are included.\n"
    )

    file.write(
        "Average order value is the arithmetic mean of qualifying "
        "customer order values.\n"
    )

    file.write(
        "Unique products counts distinct StockCode values. "
        "It does not necessarily represent distinct physical "
        "merchandise products.\n"
    )

    file.write(
        "Line records represent transaction rows, not necessarily "
        "individual physical items.\n"
    )

    file.write(
        "The analysis excludes cancellations, zero-value records, "
        "bad-debt adjustments, and transactions without known "
        "customer IDs.\n"
    )

    file.write(
        "Order value bands are analytical groupings and not "
        "universal industry standards.\n"
    )

    file.write(
        "Order values are historical transaction measures, "
        "not confirmed accounting revenue.\n"
    )


# ------------------------------------------------------------
# 12. FINAL OUTPUT
# ------------------------------------------------------------

print("\nREPORT SAVED:")
print(REPORT_FILE)

print("\nOUTPUT FILES")
print("-" * 75)
print(ORDER_DETAIL_FILE)
print(CUSTOMER_SUMMARY_FILE)
print(ORDER_SEGMENT_FILE)
print(TOP_ORDERS_FILE)
print(REPORT_FILE)

print("\nCUSTOMER ORDER VALUE & BASKET ANALYSIS COMPLETED.")
print("=" * 75)

if not all(checks.values()):
    raise ValueError(
        "One or more validation checks failed. "
        "Review the validation results."
    )
