# Project Report
## DA-W3-003 – Enterprise Customer Behaviour, Revenue Intelligence & Business Performance Analytics

## 1. Executive summary

This project analyses the Online Retail II transaction dataset to understand revenue performance, customer purchasing behaviour, product activity, and geographic contribution. The workflow combines Python-based data preparation, SQLite-based analytical querying, and an interactive Power BI report.

The cleaned business-ready master dataset contains **1,033,036 rows and 30 columns**, after removing **34,335 duplicate rows** from the original **1,067,371 rows**. Positive sales total **£20,476,634.02**, while net transaction value after cancellation and bad-debt values is **£18,855,533.70**.

The transaction-based customer analysis identifies **5,878 eligible customers**. Of these, **4,255 are repeat customers** and **1,623 are one-time customers**, giving a repeat customer rate of **72.39%**. Repeat customers contribute **96.78%** of identified-customer sales.

## 2. Business questions

The analysis was designed to address the following questions:

1. How does positive sales performance change over time?
2. How much revenue is associated with cancellations and bad-debt transactions?
3. How many identified customers are repeat versus one-time customers?
4. Which customers contribute the most positive sales?
5. Which products and countries contribute most to revenue?
6. How are customers distributed across the RFM segments produced by the project analysis?

## 3. Data and preparation

### Source and coverage

- Dataset: Online Retail II
- Date coverage: 1 December 2009 to 9 December 2011
- Original rows: 1,067,371
- Duplicate rows removed: 34,335
- Cleaned master rows: 1,033,036
- Cleaned master columns: 30

### Quality checks

The project audit recorded:

- 0 duplicate rows remaining after the duplicate-removal step
- 1 missing invoice value
- 1,301 missing product descriptions
- 235,151 missing Customer IDs

Customer-level metrics are calculated on eligible, identified-customer records rather than assuming every transaction has a known Customer ID.

## 4. Transaction performance

| Measure | Value |
|---|---:|
| Positive sales | £20,476,634.02 |
| Cancellation indicator value | -£1,462,424.18 |
| Bad-debt value | -£158,676.14 |
| Net transaction value | £18,855,533.70 |
| Distinct invoices | 53,628 |
| Countries | 43 |
| Normalised products used in analysis | 4,745 |

Net transaction value is the sum of positive sales, cancellation indicator value, and bad-debt value as classified in the project dataset.

## 5. Customer behaviour

The validated transaction-based customer population contains 5,878 eligible customers and 36,969 customer invoices.

| Measure | Value |
|---|---:|
| Eligible customers | 5,878 |
| Repeat customers | 4,255 |
| One-time customers | 1,623 |
| Repeat customer rate | 72.39% |
| Repeat-customer share of identified-customer sales | 96.78% |

The repeat-customer rate is calculated as:

`Repeat Customers / Eligible Customers × 100`

`4,255 / 5,878 × 100 = 72.39%`

The one-time and repeat customer counts reconcile to the eligible-customer total:

`4,255 + 1,623 = 5,878`

## 6. Customer value and geographic findings

### High-value customers

| Customer ID | Positive sales |
|---|---:|
| 18102 | £580,987.04 |
| 14646 | £528,602.52 |

### Country performance

The United Kingdom recorded **£17,410,569.69** in positive sales, approximately **85.03%** of total positive sales. The country analysis covers 43 countries.

## 7. RFM segmentation

The RFM segmentation output imported into Power BI contains **5,942 distinct customers**. Its segment labels include Champions, Loyal Customers, Potential Loyalists, At Risk, Hibernating, Others, and New Customers.

**Population reconciliation note:** the RFM output's 5,942 customers differs from the transaction-based KPI population of 5,878 eligible customers. Keep the populations separately labelled. Before presenting them as directly comparable, document and verify the exact eligibility rules and source population used to generate the RFM file.

## 8. SQL implementation

The cleaned transaction data was loaded into a SQLite table named `retail_transactions` (1,033,036 rows × 30 columns). Four analytical views were created:

- `vw_monthly_sales_performance`
- `vw_customer_sales_performance`
- `vw_product_sales_performance`
- `vw_country_sales_performance`

These views organise core business questions into reusable SQL outputs for reporting and validation.

## 9. Power BI implementation

The Customer Behaviour & RFM Analysis page includes:

- KPI cards: eligible customers, repeat customers, one-time customers, repeat customer rate, and customer invoices
- Top 10 customers by positive sales
- Customer distribution by RFM segment
- Repeat versus one-time customers comparison
- Country slicer
- Transaction year-month slicer

The country and month slicers were tested against the transaction-based visuals. The leading Top 10 customer sales values were checked against the SQL analysis:

- Customer 18102: £580,987.04
- Customer 14646: £528,602.52

## 10. Recommendations and business implications

Based on the observed results:

1. **Prioritise retention:** repeat customers represent 72.39% of the eligible customer population and contribute 96.78% of identified-customer sales. Retention and repeat-purchase initiatives deserve attention.
2. **Review high-value customer relationships:** a small number of customers contribute substantial positive sales. Monitor their purchasing patterns and service needs.
3. **Track the UK market closely:** the UK contributes approximately 85.03% of positive sales, so changes in this market can materially affect overall performance.
4. **Use RFM segments for targeted engagement:** tailor campaigns to the segment definitions in the RFM output, while keeping its population definition distinct until reconciled with the transaction-based KPI population.
5. **Monitor cancellations and bad debt:** these values reduce the total from positive sales to net transaction value and should be tracked separately from standard positive sales.

## 11. Limitations and validation notes

- Customer IDs are missing on a substantial number of transaction rows; customer metrics therefore use defined eligible-customer records.
- The RFM dataset has 5,942 customers while the transaction-based KPI population has 5,878. The population definitions should be reconciled before combining these measures in one calculation or claiming they represent an identical group.
- Product counts can differ depending on whether raw descriptions/codes or normalised product values are counted. This report uses the project's normalised product count of 4,745 where stated.
- The report should be refreshed and revalidated if the source data or transformation rules change.

## 12. Conclusion

The project demonstrates an end-to-end retail analytics workflow, from data quality assessment and preparation through SQL analysis and Power BI reporting. It identifies the importance of repeat customers, the concentration of positive sales among leading customers, and the strong contribution of the UK market. The resulting dashboard provides an interactive view of customer behaviour and RFM segments to support business exploration.
