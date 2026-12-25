# Analysis Workbook

## Decision

Which mobile or digital wallet complaint issues should a Customer Operations Manager investigate and address first?

## Exercise 1: Define the Evidence & Prioritization Reasoning

### Learner Reasoning
- **Priority Focus:** Start with the leading issue (**Unauthorized transactions or other transaction problem**, `7,418` complaints / `32.16%` share) alongside the **Top 5 companies** (`81.07%` of all complaints, led by `Block, Inc.` at `8,723` and `Paypal Holdings, Inc` at `6,387`), and pair it with **Trouble accessing funds in your mobile or digital wallet** (`4,404` complaints, highest late-response rate among top issues at `3.43%` / `151` late).
- **Prioritization Signals Selected:**
  1. **Total Volume:** Measures overall investigation workload (`23,063` complaints; top 5 issues = `95.43%`).
  2. **Monthly Spike Behavior:** Separates steady baseline volume from acute surges (e.g., `2025-01` peaked at `3,455` complaints vs. `632` in `2024-12` and a 24-month mean of `961`).
  3. **Company Concentration:** Identifies whether complaints are industry-wide or concentrated in a few operators (`Block, Inc.` accounts for `37.82%` of all scoped records).
  4. **Late-Response Rate (Operational Strain):** Highlights where ops teams miss timely response windows (`3.43%` late rate on *Trouble accessing funds* vs. `2.06%` on *Unauthorized transactions*; combined, these two issues drive `53.71%` of all `566` late responses).
- **Key Data Limitation Identified:** `"Unauthorized transactions or other transaction problem"` bundles unauthorized activity with `"other transaction problem"`, creating a lack of root-cause context until drilled down further (e.g., via `Sub-issue` or complaint narratives). Additionally, raw complaint counts lack customer/transaction denominators, and timely responses (`97.55%`) do not establish complaint resolution.

---

## Analysis Record Summary

1. **Business question:** Which mobile or digital wallet complaint issues should Customer Operations investigate first based on 2024–2025 CFPB records?
2. **Metric definitions:**
   - Population: `23,063` unique CFPB complaints (`Mobile or digital wallet` sub-product, `2024-01-01` to `2025-12-31`).
   - Volume & Share: `COUNT(*)` and `COUNT(*) / SUM(COUNT(*)) OVER ()`.
   - Timely / Late Rate: `COUNT(*) FILTER (WHERE "Timely response?" = 'Yes' | 'No') / NULLIF(known_statuses, 0)`.
3. **Expected output:** Issue-level ranking, monthly trend (`YYYY-MM`), company concentration, and January 2025 spike decomposition.
4. **Query approach:** CTEs + window functions in DuckDB (`notebooks/digital_wallet_eda.ipynb`, `sql/01`–`sql/12`) and validation queries (`sql/executive_overview_validation.sql`).
5. **SQL:** See `sql/01_issue_volume.sql` through `sql/12_issue_prioritization.sql` and `sql/executive_overview_validation.sql`.
6. **Validation:** Verified against `data/inspection/coverage.json`, `output/decision_upgrade_validation.json`, and `output/executive_overview_validation.json` (`23,063` total, `23,063` unique IDs, `264` companies, `9` issues, `24` months).
7. **Interpretation & Recommended Actions:**
   - **Action 1:** Decompose `Unauthorized transactions or other transaction problem` (`7,418` complaints, `153` late) by sub-issue before assigning engineering or fraud-ops fixes.
   - **Action 2:** Triage `Trouble accessing funds in your mobile or digital wallet` (`4,404` complaints, `3.43%` late rate, `151` late) to reduce SLA bottlenecks on fund-hold cases.
   - **Action 3:** Audit the `2025-01` spike (`3,455` complaints, `+2,823` net over `2024-12`) by top company-issue pairs (`37.58%` of net spike) to distinguish one-time incidents from ongoing baseline growth.
