
import os
import pandas as pd
import matplotlib.pyplot as plt

print("\nCUSTOMER REVENUE CONTRIBUTION VISUALIZATION")
print("=" * 75)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "06_Exploratory_Data_Analysis",
    "06_Customer_Analysis"
)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\n1. LOADING CUSTOMER DATA")

customer_revenue = pd.read_csv(
    os.path.join(OUTPUT_DIR, "customer_revenue_ranking.csv")
)

customer_segments = pd.read_csv(
    os.path.join(OUTPUT_DIR, "customer_value_segment_summary.csv")
)

print("Customer records:", len(customer_revenue))
print("Customer segments:", len(customer_segments))

# ------------------------------------------------------------
# 2. PREPARE REVENUE DATA
# ------------------------------------------------------------

print("\n2. PREPARING REVENUE DATA")

customer_revenue = customer_revenue.sort_values(
    "Positive_Sales_Value",
    ascending=False
).reset_index(drop=True)

total_revenue = customer_revenue["Positive_Sales_Value"].sum()

customer_revenue["Revenue_Rank"] = range(
    1, len(customer_revenue) + 1
)

customer_revenue["Revenue_Contribution_Percent"] = (
    customer_revenue["Positive_Sales_Value"] / total_revenue * 100
)

customer_revenue["Cumulative_Revenue_Percent"] = (
    customer_revenue["Revenue_Contribution_Percent"].cumsum()
)

print("Total customers:", len(customer_revenue))
print(f"Total positive sales: £{total_revenue:,.2f}")

# ------------------------------------------------------------
# 3. CUSTOMER VALUE SEGMENT CONTRIBUTION
# ------------------------------------------------------------

print("\n3. CREATING CUSTOMER VALUE SEGMENT CHART")

customer_segments = customer_segments.sort_values(
    "Total_Positive_Sales",
    ascending=False
)

plt.figure(figsize=(10, 6))

plt.bar(
    customer_segments["Customer_Value_Segment"],
    customer_segments["Total_Positive_Sales"]
)

plt.title("Positive Sales Contribution by Customer Value Segment")
plt.xlabel("Customer Value Segment")
plt.ylabel("Positive Sales Value (£)")
plt.xticks(rotation=20)
plt.ticklabel_format(style="plain", axis="y")
plt.tight_layout()

segment_chart = os.path.join(
    OUTPUT_DIR,
    "customer_value_segment_revenue_contribution.png"
)

plt.savefig(segment_chart, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", segment_chart)

# ------------------------------------------------------------
# 4. TOP 20 CUSTOMERS
# ------------------------------------------------------------

print("\n4. CREATING TOP 20 CUSTOMER CHART")

top_20 = customer_revenue.head(20).sort_values(
    "Positive_Sales_Value",
    ascending=True
)

plt.figure(figsize=(12, 8))

plt.barh(
    top_20["Customer ID"].astype(int).astype(str),
    top_20["Positive_Sales_Value"]
)

plt.title("Top 20 Customers by Positive Sales Value")
plt.xlabel("Positive Sales Value (£)")
plt.ylabel("Customer ID")
plt.ticklabel_format(style="plain", axis="x")
plt.tight_layout()

top20_chart = os.path.join(
    OUTPUT_DIR,
    "top_20_customers_revenue_contribution.png"
)

plt.savefig(top20_chart, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", top20_chart)

# ------------------------------------------------------------
# 5. PARETO ANALYSIS
# ------------------------------------------------------------

print("\n5. CREATING CUSTOMER REVENUE PARETO CHART")

plt.figure(figsize=(12, 6))

plt.plot(
    customer_revenue["Revenue_Rank"],
    customer_revenue["Cumulative_Revenue_Percent"]
)

plt.axhline(
    y=80,
    linestyle="--",
    label="80% Revenue Reference"
)

plt.title("Customer Revenue Concentration (Pareto Analysis)")
plt.xlabel("Customer Rank")
plt.ylabel("Cumulative Positive Sales Contribution (%)")
plt.ylim(0, 105)
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

pareto_chart = os.path.join(
    OUTPUT_DIR,
    "customer_revenue_pareto_analysis.png"
)

plt.savefig(pareto_chart, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", pareto_chart)

# ------------------------------------------------------------
# 6. CUSTOMER REVENUE DISTRIBUTION
# ------------------------------------------------------------

print("\n6. CREATING CUSTOMER REVENUE DISTRIBUTION")

plt.figure(figsize=(10, 6))

plt.hist(
    customer_revenue["Positive_Sales_Value"],
    bins=50
)

plt.title("Distribution of Customer Positive Sales Value")
plt.xlabel("Customer Positive Sales Value (£)")
plt.ylabel("Number of Customers")
plt.tight_layout()

distribution_chart = os.path.join(
    OUTPUT_DIR,
    "customer_revenue_distribution.png"
)

plt.savefig(distribution_chart, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", distribution_chart)

# ------------------------------------------------------------
# 7. VALIDATION
# ------------------------------------------------------------

print("\n7. VALIDATION")
print("-" * 75)

checks = {
    "Customer revenue data is not empty":
        len(customer_revenue) > 0,

    "No missing customer IDs":
        customer_revenue["Customer ID"].notna().all(),

    "Customer IDs are unique":
        customer_revenue["Customer ID"].is_unique,

    "Customer positive sales are non-negative":
        (customer_revenue["Positive_Sales_Value"] >= 0).all(),

    "Revenue contribution totals approximately 100%":
        abs(customer_revenue["Revenue_Contribution_Percent"].sum() - 100) < 0.01,

    "Cumulative revenue ends at approximately 100%":
        abs(customer_revenue["Cumulative_Revenue_Percent"].iloc[-1] - 100) < 0.01,

    "Customer segment data is not empty":
        len(customer_segments) > 0,

    "All four chart files exist":
        all(os.path.exists(path) for path in [
            segment_chart,
            top20_chart,
            pareto_chart,
            distribution_chart
        ])
}

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

print("\nValidation passed:", sum(checks.values()), "/", len(checks))

if not all(checks.values()):
    raise ValueError("One or more validation checks failed.")

# ------------------------------------------------------------
# 8. FINAL BUSINESS SUMMARY
# ------------------------------------------------------------

print("\n8. FINAL BUSINESS SUMMARY")
print("-" * 75)

top_10_share = (
    customer_revenue.head(10)["Positive_Sales_Value"].sum()
    / total_revenue * 100
)

customers_for_80 = (
    customer_revenue["Cumulative_Revenue_Percent"].ge(80).idxmax() + 1
)

print("Total customers:", len(customer_revenue))
print(f"Total positive sales: £{total_revenue:,.2f}")
print(f"Top 10 customer contribution: {top_10_share:.2f}%")
print("Customers required to reach 80% sales:", customers_for_80)

print("\nCUSTOMER REVENUE VISUALIZATION COMPLETED.")
print("=" * 75)