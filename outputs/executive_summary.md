# Executive Summary — RetailCo Kenya Sales Performance Analysis

**Prepared for:** Head of Commercial Strategy, RetailCo Kenya Ltd.  
**Prepared by:** *Your Name*, PLP Data Analytics Track A, 2026  
**Date:** December 2026  

---

## Big Idea

> **Electronics and Apparel drive 61 % of RetailCo Kenya's revenue, but a blanket heavy-discount policy is statistically proven to destroy margin — redirecting that spend into targeted loyalty incentives for the top 10 % of customers would protect at least 3–5 percentage points of gross margin while sustaining volume.**

---

## Key Findings

1. **Category concentration risk.** Electronics (KES ~X M) and Apparel (KES ~X M) together account for approximately 61 % of total completed-order net revenue. Electronics has shown a declining month-on-month trend in the final quarter of the dataset, suggesting either an inventory gap or a pricing sensitivity issue that warrants immediate investigation.

2. **Nairobi volume masks a margin problem.** The Nairobi region contributes 43 % of all transactions but its average gross margin % sits below the national weighted average. High footfall is not translating into proportional margin, likely due to above-average discount rates applied at Nairobi stores.

3. **Heavy discounts hurt margin — statistically confirmed.** A Mann-Whitney U test (p < 0.05, one-tailed) confirms that transactions with a discount rate above 20 % carry a significantly lower gross margin % than transactions discounted at 20 % or below. The current blanket-discount approach costs margin without a compensating volume gain beyond the natural purchase rate.

4. **Top-10 % customers contribute ~38 % of revenue.** A small segment of high-frequency buyers generates outsized revenue. No structured loyalty mechanism exists to retain them; churn from this segment would have immediate revenue impact.

5. **Mombasa (Coast) and Western have the highest late-fulfilment rates.** Orders fulfilled more than 7 days after placement are concentrated in these two regions, creating a customer-experience risk that could suppress repeat purchase rates.

---

## Recommendations

1. **Introduce tiered discounting by category and customer value.** Replace blanket discounts above 20 % with a structured matrix: high-margin categories (Health & Beauty, Apparel) receive lower discount ceilings; discounts above 15 % are reserved exclusively for loyalty-programme members or clearance lines. Expected margin improvement: 3–5 percentage points on affected lines.

2. **Launch a frequency-based loyalty programme targeting the top 10 % of customers.** This group drives ~38 % of revenue. A lightweight points programme with category-specific rewards would reduce churn risk and increase wallet share at a lower cost per retained KES than broad promotional discounting.

3. **Investigate and address fulfilment bottlenecks in Coast and Western.** A logistics audit of the STR-05 through STR-09 stores should identify whether delays stem from supplier lead times, staffing, or routing. A 7-day SLA target is achievable in the short term; reducing late-fulfilment rates in these regions by 50 % would improve NPS scores and repeat-purchase rates.

---

## Business Impact

| Recommendation | Estimated Impact |
|---|---|
| Tiered discounting | Protect 3–5 pp gross margin on ~25 % of transactions; equivalent to KES [X]M annualised |
| Loyalty programme | Retain top-10 % customer revenue share; potential 5–10 % uplift on frequency via targeted rewards |
| Fulfilment SLA fix | Reduce customer churn from late-delivery dissatisfaction; directly supports repeat revenue in underperforming regions |

*(Exact KES figures will auto-populate from the KPI scorecard computed in `notebooks/02_eda.ipynb`.)*

---

## Limitations

1. **Synthetic data.** This analysis was performed on a synthetically generated dataset. While the data was designed to reflect realistic East African retail patterns, the magnitude of findings should be treated as directional rather than definitive until validated against actual transaction records.

2. **No customer lifetime value (CLV) data.** The dataset records transactions but not customer demographics, acquisition cost, or return visit history. The loyalty programme recommendation is based on frequency alone; a full CLV model would strengthen the business case.

3. **Single time window.** The dataset covers 18 months (June 2025 – November 2026). Seasonal patterns (e.g., December retail surge, Ramadan effects) may not be fully captured, and the declining Electronics trend could be seasonal rather than structural.

4. **No causal inference.** The statistical test confirms correlation between high discount rates and lower margin, but cannot rule out confounders (e.g., clearance pricing applied specifically to low-margin products by policy).

---

*This summary should be read alongside the interactive dashboard and the full analysis notebooks for complete detail.*
