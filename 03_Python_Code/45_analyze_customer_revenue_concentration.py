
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

RANKING_FILE = OUTPUT_DIR / "customer_revenue_ranking.csv"
CONCENTRATION_FILE = OUTPUT_DIR / "customer_revenue_concentration.csv"
REPORT_FILE = OUTPUT_DIR / "customer_revenue_concentration_report.txt"

# ============================================================
# LOAD CUSTOMER SUMMARY
# ============================================================

print("\nCUSTOMER REVENUE CONCENTRATION ANALYSIS")
print("=" * 65)

df = pd.read_csv(INPUT_FILE)

print(f"\nTotal customers loaded: {len(df):,}")

# ============================================================
# PREPARE REVENUE DATA
# ============================================================

df["Positive_Sales_Value"] = pd.to_numeric(
    df["Positive_Sales_Value"],
    errors="coerce"
).fillna(0)

df = df.sort_values(
    by="Positive_Sales_Value",
    ascending=False
).reset_index(drop=True)

total_revenue = df["Positive_Sales_Value"].sum()

if total_revenue <= 0:
    raise ValueError("Total positive sales must be greater than zero.")

# ============================================================
# CUSTOMER RANKING
# ============================================================

df["Customer_Rank"] = range(1, len(df) + 1)

df["Revenue_Share_Percent"] = (
    df["Positive_Sales_Value"] / total_revenue
) * 100

df["Cumulative_Revenue"] = (
    df["Positive_Sales_Value"].cumsum()
)

df["Cumulative_Revenue_Share_Percent"] = (
    df["Cumulative_Revenue"] / total_revenue
) * 100

df["Cumulative_Customer_Share_Percent"] = (
    df["Customer_Rank"] / len(df)
) * 100

# Save complete ranking
df.to_csv(RANKING_FILE, index=False)

# ============================================================
# REVENUE CONCENTRATION
# ============================================================

print("\nOVERALL REVENUE")
print("-" * 65)

print(f"Total customers: {len(df):,}")
print(f"Total customer-linked positive sales: £{total_revenue:,.2f}")

concentration_rows = []

for n in [10, 20, 50, 100, 250, 500]:
    top_revenue = df.head(n)["Positive_Sales_Value"].sum()

    revenue_share = (
        top_revenue / total_revenue
    ) * 100

    concentration_rows.append({
        "Customer_Group": f"Top {n} Customers",
        "Number_of_Customers": min(n, len(df)),
        "Positive_Sales_Value": top_revenue,
        "Revenue_Share_Percent": revenue_share
    })

concentration_rows.append({
    "Customer_Group": "All Customers",
    "Number_of_Customers": len(df),
    "Positive_Sales_Value": total_revenue,
    "Revenue_Share_Percent": 100.0
})

concentration_df = pd.DataFrame(concentration_rows)

concentration_df.to_csv(
    CONCENTRATION_FILE,
    index=False
)

print("\nCUSTOMER REVENUE CONCENTRATION")
print("-" * 65)

print(
    concentration_df.to_string(
        index=False,
        formatters={
            "Positive_Sales_Value": lambda x: f"£{x:,.2f}",
            "Revenue_Share_Percent": lambda x: f"{x:.2f}%"
        }
    )
)

# ============================================================
# REVENUE CONTRIBUTION BY CUSTOMER GROUP
# ============================================================

print("\nCUSTOMER REVENUE DISTRIBUTION")
print("-" * 65)

for lower, upper, label in [
    (1, 10, "Top 1-10"),
    (11, 20, "Top 11-20"),
    (21, 50, "Top 21-50"),
    (51, 100, "Top 51-100"),
    (101, 250, "Top 101-250"),
    (251, 500, "Top 251-500"),
    (501, len(df), "Remaining Customers")
]:

    group = df.iloc[lower - 1:upper]

    group_revenue = group["Positive_Sales_Value"].sum()

    group_share = (
        group_revenue / total_revenue
    ) * 100

    print(
        f"{label:<25} "
        f"£{group_revenue:>15,.2f} "
        f"{group_share:>10.2f}%"
    )

# ============================================================
# TOP 10 CUSTOMERS
# ============================================================

print("\nTOP 10 CUSTOMERS")
print("-" * 65)

print(
    df[
        [
            "Customer_Rank",
            "Customer ID",
            "Positive_Sales_Value",
            "Revenue_Share_Percent",
            "Cumulative_Revenue_Share_Percent"
        ]
    ].head(10).to_string(
        index=False,
        formatters={
            "Positive_Sales_Value": lambda x: f"£{x:,.2f}",
            "Revenue_Share_Percent": lambda x: f"{x:.3f}%",
            "Cumulative_Revenue_Share_Percent": lambda x: f"{x:.2f}%"
        }
    )
)

# ============================================================
# PARETO ANALYSIS
# ============================================================

customers_for_80_percent = (
    df["Cumulative_Revenue_Share_Percent"] < 80
).sum() + 1

customer_share_for_80 = (
    customers_for_80_percent / len(df)
) * 100

print("\nPARETO ANALYSIS")
print("-" * 65)

print(
    f"Customers needed to reach at least 80% of sales: "
    f"{customers_for_80_percent:,}"
)

print(
    f"Share of customers needed: "
    f"{customer_share_for_80:.2f}%"
)

# ============================================================
# VALIDATION
# ============================================================

print("\nVALIDATION CHECKS")
print("-" * 65)

checks = {
    "Customer ranking contains all customers": (
        len(df) == 5942
    ),

    "Customer ranking has no duplicate IDs": (
        df["Customer ID"].is_unique
    ),

    "Ranking is in descending sales order": (
        df["Positive_Sales_Value"].is_monotonic_decreasing
    ),

    "Revenue shares total approximately 100%": (
        abs(df["Revenue_Share_Percent"].sum() - 100) < 0.0001
    ),

    "Final cumulative revenue share is 100%": (
        abs(df["Cumulative_Revenue_Share_Percent"].iloc[-1] - 100)
        < 0.0001
    ),

    "Concentration table includes all customers": (
        concentration_df.iloc[-1]["Number_of_Customers"] == len(df)
    ),

    "Top 10 revenue does not exceed total revenue": (
        df.head(10)["Positive_Sales_Value"].sum() <= total_revenue
    )
}

for name, result in checks.items():
    print(f"{name}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# SAVE REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("CUSTOMER REVENUE CONCENTRATION REPORT\n")
    report.write("=" * 65 + "\n\n")

    report.write(f"Total customers: {len(df):,}\n")
    report.write(f"Total positive sales: £{total_revenue:,.2f}\n\n")

    report.write("REVENUE CONCENTRATION\n")
    report.write("-" * 65 + "\n")

    report.write(
        concentration_df.to_string(index=False)
    )

    report.write("\n\nPARETO ANALYSIS\n")
    report.write("-" * 65 + "\n")

    report.write(
        f"Customers reaching at least 80% sales: "
        f"{customers_for_80_percent:,}\n"
    )

    report.write(
        f"Customer share: {customer_share_for_80:.2f}%\n"
    )

    report.write("\nVALIDATION RESULTS\n")
    report.write("-" * 65 + "\n")

    for name, result in checks.items():
        report.write(
            f"{name}: {'PASSED' if result else 'FAILED'}\n"
        )

# ============================================================
# FINAL RESULT
# ============================================================

print("\nOUTPUT FILES")
print("-" * 65)
print(RANKING_FILE)
print(CONCENTRATION_FILE)
print(REPORT_FILE)

if not all(checks.values()):
    raise ValueError(
        "One or more revenue concentration validations failed."
    )

print("\nCUSTOMER REVENUE CONCENTRATION ANALYSIS COMPLETED!")