"""Align the main EDA with the executive dashboard, preserving prior SQL cells."""
from pathlib import Path
import asyncio, copy, hashlib, json, os, shutil, sys
import pandas as pd
import nbformat as nbf

ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'notebooks/digital_wallet_eda_decision_verified.ipynb'
BACKUP=ROOT/'notebooks/before_executive_eda_update.ipynb'
if not BACKUP.exists():shutil.copy2(PATH,BACKUP)
old=nbf.read(BACKUP,as_version=4)
nb=copy.deepcopy(old)
old_code=[c.source for c in old.cells if c.cell_type=='code']
raw=pd.read_csv(ROOT/'data/raw/digital_wallet_2024_2025.csv',dtype=str)

nb.cells[0].source='''# Digital Wallet Complaint Operations
## Exploratory data analysis and executive dashboard evidence

**Audience:** Customer Operations Manager at a digital payments business.

**Business decision:** Which complaint issues should the team investigate and address first?

**Population:** 23,063 published CFPB complaints in the **Mobile or digital wallet** sub-product, received from January 1, 2024 through December 31, 2025. This is the frozen December 7, 2026 snapshot. Each row represents one complaint, not one customer or transaction.

**Primary dashboard:** `output/wallet_executive_overview.pbix`, a separate single-page executive report. It combines five KPI groups, company concentration, monthly trends, an issue table, response timeliness, recorded outcomes and sidebar filters. The earlier multi-page report remains a supporting artifact.

**How to use this notebook:** Run all cells in order. The loader uses a local CSV when available and requests an upload in Colab when needed. DuckDB SQL provides the analytical calculations. pandas handles preparation and matplotlib creates supporting charts. Existing Q1-Q13 code cells are preserved. Section 14 adds the executive dashboard evidence and filter checks.

### Executive findings and recommended investigations

1. **Focus the initial issue review.** Unauthorized transactions or other transaction problem accounts for 7,418 complaints (32.16%). The five largest issues cover 95.43% of the extract. Review the corresponding payment-dispute and fund-access journeys using internal case evidence before recommending a specific process change. See Q1 and 14C.
2. **Investigate the January 2025 concentration.** Volume increased from 632 in December 2024 to 3,455 in January 2025 (+446.68%). Two Block company-issue pairs contributed +1,061, or 37.58% of the net increase. Check incident history, submission channels and operational changes before assigning a cause. See Q4 and Q11.
3. **Review late-response workload and rate together.** The leading issue has 153 late responses (2.06%). Trouble accessing funds in your mobile or digital wallet has 151 (3.43%). Together they contribute 53.71% of late responses. Use these public cohorts as benchmarks for response-assignment, escalation and follow-up reviews in the business's own case data. See Q6, Q12 and 14C.

### Scope and limitations

- The extract covers all 24 months and contains 264 distinct company-name values. Company labels are preserved; they are not resolved into corporate groups or market-share estimates.
- Complaint counts are **not normalized by active customers or transaction volume**. A company rank does not establish a worse per-user complaint rate.
- Complaints are allegations, not verified misconduct. A timely response does not establish resolution or consumer satisfaction.
- `company_response_to_consumer` records an outcome category. It does not provide a verified resolved/unresolved flag, litigation status or monetary relief amount.
- `date_sent_to_company` is a CFPB referral timestamp. Its interval from receipt is a routing interval, not company response or resolution duration.
- Sub-issue is missing in all records. State is missing in 541 records (2.35%). Missing optional tags or public responses remain unknown.
- The 98% timely-response target is **illustrative**, not an agreed internal SLA or a CFPB threshold. The earlier quadrant uses full-period issue means, a separate descriptive rule.
- A frozen snapshot cannot prove publication completeness or historical revisions. Two years and a mean line do not establish seasonality or a cause of change.

Source: https://www.consumerfinance.gov/data-research/consumer-complaints/
'''

nb.cells[1].source='''## Data dictionary and schema mapping

The CSV is the source of record. Notebook field names use lower snake case after the loader normalizes the headers. Power BI table `Complaints` retains the source header names.

| CSV / Power BI column | Notebook field | Type and analytical use |
|---|---|---|
| Date received | date_received | Parsed datetime; source calendar date defines the received cohort and month. |
| Product | product | Text; Money transfer, virtual currency, or money service throughout this extract. |
| Sub-product | sub_product | Text; Mobile or digital wallet throughout the scoped population. |
| Issue | issue | Text; exact reported issue category. Nine distinct values. |
| Sub-issue | sub_issue | Optional text; entirely missing in this extract. |
| Company public response | company_public_response | Optional public-facing company statement; unknown when missing. |
| Company | company | Text; exact company-name label, not an entity-resolved corporate group. |
| State | state | Mailing-state text; 541 missing values remain unknown. |
| ZIP code | zip_code | Text; preserve leading zeros and masked values. |
| Tags | tags | Optional text; a missing tag does not establish absence of the characteristic. |
| Submitted via | submitted_via | Text; complaint submission channel. |
| Date sent to company | date_sent_to_company | Source timestamp text; parsed for referral/routing checks only. |
| Company response to consumer | company_response_to_consumer | Text; recorded response category, not verified resolution status. |
| Timely response? | timely_response | Text; Yes or No. Unknown values must be counted separately. |
| Complaint ID | complaint_id | Text identifier; uniqueness is validated before row counts. |

### Dashboard metric dictionary

| Display / Power BI measure | Definition and denominator |
|---|---|
| Published complaints / Total Complaints | Complaint rows after the current filters. Full-extract default: 23,063. |
| Companies reported / Companies Reported | Distinct company labels in the current selection. Default: 264. |
| 2025 vs 2024 change / Annual Change % | (2025 count - 2024 count) / 2024 count. Ignore the Year slicer for this fixed comparison, retain company/issue filters. Default: +190.04%. |
| Late responses / Late Complaints | Count Timely response? = No. Default: 566. |
| Late rate / Late Response Rate | No / (Yes + No) within the displayed cohort. Default: 2.45%. |
| Timely response rate / Timely Response % | Yes / (Yes + No) within the displayed cohort. Default: 97.55%. |
| Leading issue share / Top Issue Share | Largest issue count / all complaints in the current selection. Default: 32.16%. |
| Issue-table Selection share / Executive Issue Share | Issue-row count / all complaints in the current Year/Company/Issue selection, before restricting to the five displayed rows. |
| Top 5 company coverage / Executive Company Title | Sum the five largest company counts and divide by the applicable period/issue total across companies. Default: 81.07%. |
| Top 5 issue coverage / Executive Issue Title | Sum the five largest issue counts and divide by the selected cohort total. Default: 95.43%. |
| Recorded response outcomes | Count and share by exact company_response_to_consumer category in the current selection. |
| Monthly peak / Executive Trend Title | Highest monthly count in the current selection; ties use the earliest year-month. |
| Late-response workload / Executive Action Note | The two issues with the largest late-response counts in the current selection. This is not the earlier quadrant rule. |

Power BI helper `Issue Wrapped` inserts line breaks into the original Issue text for display. Replacing each line break with a space reproduces the original value. It is not an additional issue classification. In the issue-table denominator, `REMOVEFILTERS(Complaints[Issue Wrapped])` clears the displayed row and Top N restriction while retaining Year, Company and original Issue slicers.
'''

# Remove obsolete exercise prompts from the portfolio narrative, without altering analytical code.
clean=[]
for c in nb.cells:
    if c.cell_type=='markdown':
        if c.source.startswith('**Interpretation exercise**'):
            if 'Learner interpretation pending.' in c.source:continue
            c.source=c.source.replace('**Interpretation exercise**\n\n','',1)
        if c.source.startswith('## Reviewed finding and remaining work'):
            c.source='''## Synthesis of Q1-Q10

The leading issue contributes 7,418 complaints (32.16%). Block and PayPal are the largest company-volume cohorts and both cover all 24 months. Their leading-issue shares are 37.73% and 28.39% within their own wallet complaint populations. This comparison describes complaint composition, not per-customer incidence.

The response analysis separates recorded company actions from timely/late status. Use Q11-Q13 for the spike decomposition and descriptive priority rule. Section 14 aligns these results with the single-page executive dashboard and provides explicit filter/denominator checks.'''
        c.source=c.source.replace('These outputs back the dashboard upgrades. Existing Q5–Q10 calculations remain intact.','These outputs support the earlier multi-page dashboard and its descriptive priority quadrant. Existing Q5-Q10 calculations remain intact. The primary single-page executive report is aligned in section 14.')
    clean.append(c)
nb.cells=clean
assert [c.source for c in nb.cells if c.cell_type=='code']==old_code

def md(s):nb.cells.append(nbf.v4.new_markdown_cell(s))
def code(s):nb.cells.append(nbf.v4.new_code_cell(s))
md('''## 14. Single-page executive dashboard alignment

This section supplies the exact default-view outputs for `wallet_executive_overview.pbix`. It adds executive summaries and filter checks to the existing analysis without expanding the source population or adding unsupported fields.

The issue table reports **selection share**, while company volume and company-plus-issue share of the full extract answer different questions. Sections 14F-14G demonstrate those denominators. SQL outputs below use percentages from 0 to 100 for readability; Power BI percentage measures store fractions and apply percentage formatting.
''')

analyses=[
('A. KPI population, annual comparison and timeliness',
'''**Business question:** What population and performance context does the overview show before filters?

**Metric definition:** Count complaint rows and distinct labels. Timely/late percentages use Yes + No. Annual change uses 2024 volume as its denominator.

**Expected output:** One row with 23,063 complaints, 264 companies, 9 issues, 24 months, 22,497 timely, 566 late and no unknown timely statuses.

**Query approach:** Aggregate the scoped table once, then derive the two rates and fixed calendar-year change.''',
'''WITH totals AS (
 SELECT COUNT(*) AS total_complaints,
        COUNT(DISTINCT complaint_id) AS unique_ids,
        COUNT(DISTINCT company) AS companies_reported,
        COUNT(DISTINCT issue) AS distinct_issues,
        COUNT(DISTINCT DATE_TRUNC('month',date_received)) AS months,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses,
        COUNT(*) FILTER (WHERE EXTRACT(YEAR FROM date_received)=2024) AS complaints_2024,
        COUNT(*) FILTER (WHERE EXTRACT(YEAR FROM date_received)=2025) AS complaints_2025
 FROM digital_wallet_2024_2025
)
SELECT *, total_complaints-known_statuses AS unknown_statuses,
       ROUND(100.0*timely_count/NULLIF(known_statuses,0),2) AS timely_pct,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_pct,
       ROUND(100.0*(complaints_2025-complaints_2024)/NULLIF(complaints_2024,0),2) AS annual_change_pct
FROM totals;''',
'''assert r14a.loc[0,'total_complaints'] == r14a.loc[0,'unique_ids'] == 23063
assert r14a.loc[0,'companies_reported'] == 264
assert r14a.loc[0,'distinct_issues'] == 9 and r14a.loc[0,'months'] == 24
assert r14a.loc[0,'timely_count'] == 22497 and r14a.loc[0,'late_count'] == 566
assert r14a.loc[0,'unknown_statuses'] == 0
assert r14a.loc[0,'timely_pct'] == 97.55 and r14a.loc[0,'late_pct'] == 2.45
assert r14a.loc[0,'annual_change_pct'] == 190.04''',
'''**Interpretation:** The default page describes the same frozen wallet population as Q1-Q13. The 264 companies are distinct source labels. Volume grew by 190.04%, while the full-period timely rate is 97.55%.

**Recommended use:** Keep the received period and source snapshot visible. Use the growth card as a fixed-year comparison and investigate the composition of the growth before attributing it to deteriorating service. The gauge's 98% target remains illustrative.'''),
('B. Top-five company concentration and coverage',
'''**Business question:** How much recorded workload is concentrated in the five largest company cohorts?

**Metric definition:** Company complaints divided by all 23,063 complaints. Top-five coverage is the five largest company counts divided by that same full denominator.

**Expected output:** Five ranked companies with counts, active months, company share and repeated Top 5 coverage of 81.07%.

**Query approach:** Aggregate all companies, rank them, calculate full-population windows, and apply the final Top 5 restriction last. Do not sum the repeated denominator or coverage fields.''',
'''WITH company_counts AS (
 SELECT company, COUNT(*) AS complaint_count,
        COUNT(DISTINCT DATE_TRUNC('month',date_received)) AS months_active
 FROM digital_wallet_2024_2025 GROUP BY company
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (ORDER BY complaint_count DESC,company ASC) AS company_rank
 FROM company_counts
), context AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total,
        SUM(CASE WHEN company_rank<=5 THEN complaint_count ELSE 0 END) OVER () AS top5_count
 FROM ranked
)
SELECT company_rank,company,complaint_count,months_active,extract_total,
       ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS company_share_pct,
       ROUND(100.0*top5_count/NULLIF(extract_total,0),2) AS top5_coverage_pct
FROM context WHERE company_rank<=5 ORDER BY company_rank;''',
'''assert r14b.complaint_count.tolist() == [8723,6387,1758,1008,822]
assert r14b.extract_total.eq(23063).all()
assert r14b.top5_coverage_pct.eq(81.07).all()
assert r14b.loc[0,'company_share_pct'] == 37.82
assert r14b.iloc[:2].months_active.eq(24).all()''',
'''**Interpretation:** Five company labels account for 18,698 complaints, or 81.07% of the extract. Block and PayPal remain the largest workload cohorts and have complaints in all 24 months.

**Recommended use:** Use these cohorts for external complaint-pattern benchmarking and deeper issue/time comparisons. Do not interpret 81.07% as market share or infer which company has the worst per-user service rate.'''),
('C. Executive issue table: volume, selection share and late rate',
'''**Business question:** Which leading issues combine substantial complaint volume with response delays?

**Metric definition:** Issue share uses the complete selected complaint cohort before limiting to five displayed rows. Late rate uses Yes + No within each issue. In this default-view SQL, the selection is the full extract.

**Expected output:** The five largest issues with count, share, late count and late rate. They cover 95.43% of all complaints.

**Query approach:** Aggregate all nine issues and compute the full denominator before the final Top 5 filter. Put late counts beside rates rather than ranking a small cohort by percentage alone.''',
'''WITH issue_counts AS (
 SELECT issue, COUNT(*) AS complaint_count,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM digital_wallet_2024_2025 GROUP BY issue
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (ORDER BY complaint_count DESC,issue ASC) AS issue_rank
 FROM issue_counts
), context AS (
 SELECT *, SUM(complaint_count) OVER () AS selection_total,
        SUM(CASE WHEN issue_rank<=5 THEN complaint_count ELSE 0 END) OVER () AS top5_count
 FROM ranked
)
SELECT issue_rank,issue,complaint_count,selection_total,
       ROUND(100.0*complaint_count/NULLIF(selection_total,0),2) AS selection_share_pct,
       late_count,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_rate_pct,
       ROUND(100.0*top5_count/NULLIF(selection_total,0),2) AS top5_coverage_pct
FROM context WHERE issue_rank<=5 ORDER BY issue_rank;''',
'''assert r14c.complaint_count.tolist() == [7418,6784,4404,2531,871]
assert r14c.selection_total.eq(23063).all()
assert r14c.top5_coverage_pct.eq(95.43).all()
assert r14c.iloc[0].selection_share_pct == 32.16
assert r14c.iloc[0].late_count == 153 and r14c.iloc[0].late_rate_pct == 2.06
assert r14c.iloc[2].late_count == 151 and r14c.iloc[2].late_rate_pct == 3.43''',
'''**Interpretation:** The five largest issues contribute 22,008 complaints (95.43%). The leading issue has more complaints, while fund-access complaints have a higher late rate. The remaining four issues still matter, including the smaller adding-money cohort with a 4.00% late rate in Q12.

**Recommended use:** Review the payment-dispute workload and fund-access response workflow together. The executive table is a high-coverage summary, not evidence that the four smaller issues can be ignored.'''),
('D. Response-outcome donut: counts and shares',
'''**Business question:** What actions did companies record in response to the complaints?

**Metric definition:** Each exact response category divided by all complaints in the selected cohort. This is not a resolution rate.

**Expected output:** Four categories whose counts reconcile to 23,063. Independently rounded shares can sum to 99.99% rather than exactly 100%.

**Query approach:** Group by the recorded response category and calculate a window-sum denominator across all categories.''',
'''SELECT company_response_to_consumer AS response_outcome,
       COUNT(*) AS complaint_count,
       SUM(COUNT(*)) OVER () AS selection_total,
       ROUND(100.0*COUNT(*)/NULLIF(SUM(COUNT(*)) OVER (),0),2) AS share_pct
FROM digital_wallet_2024_2025
GROUP BY company_response_to_consumer
ORDER BY complaint_count DESC,response_outcome ASC;''',
'''assert r14d.complaint_count.tolist() == [20571,1231,1228,33]
assert r14d.complaint_count.sum() == 23063
assert r14d.share_pct.tolist() == [89.19,5.34,5.32,0.14]
assert r14d.loc[r14d.response_outcome.eq('Untimely response'),'complaint_count'].iloc[0] == 33
assert r14a.loc[0,'late_count'] == 566''',
'''**Interpretation:** Closed with explanation is the most frequent recorded outcome at 89.19%. Monetary and non-monetary relief remain distinct. The 33 Untimely response outcomes differ from 566 No values in the separate timeliness field.

**Recommended use:** Use the outcome mix to select complaint samples for internal outcome review. Additional case evidence is required to assess whether the consumer's problem was resolved or whether an explanation was adequate.'''),
('E. Year-filter validation and company coverage',
'''**Business question:** Do the cards remain consistent when a received year is selected?

**Metric definition:** One row per year with complaint volume, company-label coverage, timeliness and that year's leading issue. The annual-change card intentionally compares both years and is not recalculated from only the selected year's rows.

**Expected output:** 5,913 complaints and 98.75% timely for 2024; 17,150 and 97.13% for 2025.

**Query approach:** Calculate yearly totals and yearly issue rankings independently, then join the one leading issue per year.''',
'''WITH base AS (
 SELECT *, EXTRACT(YEAR FROM date_received)::INTEGER AS received_year
 FROM digital_wallet_2024_2025
), annual AS (
 SELECT received_year,COUNT(*) AS complaint_count,COUNT(DISTINCT company) AS companies_reported,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM base GROUP BY received_year
), issues AS (
 SELECT received_year,issue,COUNT(*) AS issue_count,
        ROW_NUMBER() OVER (PARTITION BY received_year ORDER BY COUNT(*) DESC,issue ASC) AS issue_rank
 FROM base GROUP BY received_year,issue
)
SELECT a.received_year,a.complaint_count,a.companies_reported,a.late_count,
       ROUND(100.0*a.timely_count/NULLIF(a.known_statuses,0),2) AS timely_pct,
       i.issue AS leading_issue,i.issue_count,
       ROUND(100.0*i.issue_count/NULLIF(a.complaint_count,0),2) AS leading_issue_share_pct
FROM annual a JOIN issues i USING (received_year)
WHERE i.issue_rank=1 ORDER BY a.received_year;''',
'''assert r14e.complaint_count.tolist() == [5913,17150]
assert r14e.late_count.tolist() == [74,492]
assert r14e.timely_pct.tolist() == [98.75,97.13]
assert r14e.iloc[0].companies_reported == 168
assert r14e.iloc[0].leading_issue == 'Fraud or scam'
assert r14e.iloc[0].leading_issue_share_pct == 30.49''',
'''**Interpretation:** Year selection changes the complaint population, company-label count and leading issue. Fraud or scam leads in 2024. The full-period leading issue must not be hard-coded into a filter-aware leading-issue card.

**Recommended use:** Validate filters against these outputs before presenting a year-specific finding. The company counts describe reporting coverage and do not demonstrate market entry or exit.'''),
('F. Selected-cohort and peak-month examples',
'''**Business question:** Do the dashboard's leading-issue share and peak month use the selected cohort?

**Metric definition:** Each example is an independent, potentially overlapping cohort. The leading-issue denominator is that cohort's complaint count. The peak is its largest monthly count, with the earliest month used for ties.

**Expected output:** Four rows: full extract, 2024, Block and Fraud or scam. Do not sum these rows because their populations overlap.

**Query approach:** Build named test cohorts with UNION ALL, aggregate their issue and month counts, rank within each cohort, and join the top records to the cohort totals.''',
'''WITH cohorts AS (
 SELECT 'All complaints' AS cohort,* FROM digital_wallet_2024_2025
 UNION ALL
 SELECT 'Year = 2024' AS cohort,* FROM digital_wallet_2024_2025
 WHERE EXTRACT(YEAR FROM date_received)=2024
 UNION ALL
 SELECT 'Company = Block, Inc.' AS cohort,* FROM digital_wallet_2024_2025
 WHERE company='Block, Inc.'
 UNION ALL
 SELECT 'Issue = Fraud or scam' AS cohort,* FROM digital_wallet_2024_2025
 WHERE issue='Fraud or scam'
), totals AS (
 SELECT cohort,COUNT(*) AS complaint_count,COUNT(DISTINCT company) AS companies_reported,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM cohorts GROUP BY cohort
), issues AS (
 SELECT cohort,issue,COUNT(*) AS issue_count,
        ROW_NUMBER() OVER (PARTITION BY cohort ORDER BY COUNT(*) DESC,issue ASC) AS issue_rank
 FROM cohorts GROUP BY cohort,issue
), months AS (
 SELECT cohort,DATE_TRUNC('month',date_received)::DATE AS complaint_month,COUNT(*) AS monthly_complaints,
        ROW_NUMBER() OVER (PARTITION BY cohort ORDER BY COUNT(*) DESC,DATE_TRUNC('month',date_received) ASC) AS month_rank
 FROM cohorts GROUP BY cohort,DATE_TRUNC('month',date_received)
)
SELECT t.cohort,t.complaint_count,t.companies_reported,
       ROUND(100.0*t.timely_count/NULLIF(t.known_statuses,0),2) AS timely_pct,
       i.issue AS leading_issue,i.issue_count,
       ROUND(100.0*i.issue_count/NULLIF(t.complaint_count,0),2) AS leading_issue_share_pct,
       m.complaint_month AS peak_month,m.monthly_complaints AS peak_complaints
FROM totals t JOIN issues i USING (cohort) JOIN months m USING (cohort)
WHERE i.issue_rank=1 AND m.month_rank=1 ORDER BY t.cohort;''',
'''cohort_checks = r14f.set_index('cohort')
assert cohort_checks.loc['All complaints','complaint_count'] == 23063
assert cohort_checks.loc['All complaints','peak_complaints'] == 3455
assert cohort_checks.loc['Year = 2024','peak_complaints'] == 632
assert cohort_checks.loc['Company = Block, Inc.','complaint_count'] == 8723
assert cohort_checks.loc['Company = Block, Inc.','leading_issue_share_pct'] == 37.73
assert cohort_checks.loc['Company = Block, Inc.','peak_complaints'] == 1529
assert cohort_checks.loc['Issue = Fraud or scam','complaint_count'] == 6784
assert cohort_checks.loc['Issue = Fraud or scam','leading_issue_share_pct'] == 100.00''',
'''**Interpretation:** Selecting Block changes the denominator to 8,723 complaints and the leading-issue share to 37.73%. Selecting Fraud or scam makes the selected issue's share 100%, while its share of the full extract remains 29.42%. The dashboard's selection-share table and leading-issue card answer the first question.

**Recommended use:** State the active filters when reporting a percentage. Reset slicers and remove selected chart marks before reporting the full-extract headline. In Desktop edit mode, the native Clear All Slicers action can be activated with Ctrl+click or with the selected button and Ctrl+Enter.'''),
('G. Company-share denominator reconciliation',
'''**Business question:** How do overall company share, within-company issue share and company-plus-issue share of the full extract differ?

**Metric definition:** These are three distinct denominators. The leading issue is fixed here to Unauthorized transactions or other transaction problem for comparison with Q3 and Q9.

**Expected output:** Block's three percentages are 37.82%, 37.73% and 14.27%. PayPal is shown as a comparison cohort.

**Query approach:** Aggregate all company records and the leading-issue subset, calculate the full-extract denominator across all companies, then filter the two comparison companies last.''',
'''WITH company_counts AS (
 SELECT company,COUNT(*) AS company_complaints,
        COUNT(*) FILTER (WHERE issue='Unauthorized transactions or other transaction problem') AS leading_issue_complaints
 FROM digital_wallet_2024_2025 GROUP BY company
), context AS (
 SELECT *,SUM(company_complaints) OVER () AS extract_total FROM company_counts
)
SELECT company,company_complaints,leading_issue_complaints,extract_total,
       ROUND(100.0*company_complaints/NULLIF(extract_total,0),2) AS company_overall_share_pct,
       ROUND(100.0*leading_issue_complaints/NULLIF(company_complaints,0),2) AS leading_issue_within_company_pct,
       ROUND(100.0*leading_issue_complaints/NULLIF(extract_total,0),2) AS company_leading_issue_full_extract_pct
FROM context WHERE company IN ('Block, Inc.','Paypal Holdings, Inc')
ORDER BY company_complaints DESC,company ASC;''',
'''assert r14g.iloc[0].company_complaints == 8723
assert r14g.iloc[0].leading_issue_complaints == 3291
assert r14g.iloc[0].company_overall_share_pct == 37.82
assert r14g.iloc[0].leading_issue_within_company_pct == 37.73
assert r14g.iloc[0].company_leading_issue_full_extract_pct == 14.27
assert r14g.iloc[1].company_complaints == 6387
assert r14g.iloc[1].leading_issue_within_company_pct == 28.39''',
'''**Interpretation:** Block contributes 37.82% of all wallet complaint records. Its leading-issue complaints represent 37.73% of Block's own wallet records, or 14.27% of the full extract. Q3's 44.37% uses yet another denominator: all companies' complaints about that leading issue.

**Recommended use:** Name the denominator whenever a company percentage is quoted. Keep raw complaint concentration separate from customer-normalized incidence. None of these percentages estimates market share or verified misconduct.''')]

sql=[]
for letter,title_data in zip('abcdefg',analyses):
 title,question,query,checks,interpretation=title_data
 md('### 14'+title+'\n\n'+question)
 code(f'q14{letter} = {query!r}\nr14{letter} = con.sql(q14{letter}).df()\ndisplay(r14{letter})\n\n# Validation\n{checks}')
 md(interpretation)
 sql.append('-- 14'+title+'\n'+query)

md('''### 14H. Dashboard-to-notebook parity and final checks

The following table lists the dashboard's unfiltered headline values and their calculation evidence. Repeated period denominators are not additive metrics. The company and issue Top 5 summaries do not replace the full-population tables in Q1 and Q8.''')
code('''dashboard_parity = pd.DataFrame([
    ['Total Complaints', int(r14a.loc[0,'total_complaints']), '14A'],
    ['Companies Reported', int(r14a.loc[0,'companies_reported']), '14A'],
    ['Annual Change % (displayed percent)', float(r14a.loc[0,'annual_change_pct']), '14A'],
    ['Late Complaints', int(r14a.loc[0,'late_count']), '14A'],
    ['Late Response Rate (displayed percent)', float(r14a.loc[0,'late_pct']), '14A'],
    ['Timely Response % (displayed percent)', float(r14a.loc[0,'timely_pct']), '14A'],
    ['Top Issue Share (displayed percent)', float(r14c.iloc[0].selection_share_pct), '14C'],
    ['Top 5 company coverage percent', float(r14b.iloc[0].top5_coverage_pct), '14B'],
    ['Top 5 issue coverage percent', float(r14c.iloc[0].top5_coverage_pct), '14C'],
    ['Full-period monthly peak count', int(cohort_checks.loc['All complaints','peak_complaints']), '14F'],
    ['Illustrative timely target percent', 98.0, 'Demonstration benchmark, not observed data']
], columns=['dashboard_measure_or_display','value','evidence'])
display(dashboard_parity)

assert r1.complaint_count.sum() == r14a.loc[0,'total_complaints']
assert r4.complaint_count.sum() == r14a.loc[0,'total_complaints']
assert r12.late_count.sum() == r14a.loc[0,'late_count']
assert r14d.complaint_count.sum() == r14a.loc[0,'total_complaints']
assert r14e.complaint_count.sum() == r14a.loc[0,'total_complaints']
assert r14e.late_count.sum() == r14a.loc[0,'late_count']
assert df.company.nunique() == r14a.loc[0,'companies_reported']
assert r11.net_change.sum() == 2823
print('Executive dashboard parity passed: population, cards, Top 5 coverage, outcomes, year/company/issue cohorts and spike reconciliation.')''')

md('''## Final findings and Customer Operations recommendations

| Priority / evidence | Business implication | Recommended next investigation | Evidence needed before a process change |
|---|---|---|---|
| Leading issue: 7,418 complaints, 32.16%; Top 5 issues: 95.43% of records | A small set of issue categories accounts for most recorded workload. | Customer Operations and the payment-dispute lead should review their own matching dispute/intake journeys and select a case sample. Retain a secondary review of smaller high-late-rate issues. | Internal case narratives, transaction type, contact reasons, customer and transaction denominators. |
| January 2025: 632 to 3,455 complaints; two Block pairs explain 37.58% of the net increase | The spike warrants a targeted company-issue review rather than an assumption of a market-wide cause. | The analyst and operations owner should compare the January cohorts with December and later months, then check whether the same pattern appears in the business's own records. | Incident logs, reporting/submission changes, referral patterns and verified case history. |
| Leading issue: 153 late (2.06%); fund access: 151 late (3.43%); combined 53.71% of late records | Late workload and late rate identify related but different priorities. | The response-workflow owner should audit assignment, escalation, follow-up and case aging for the corresponding internal queues. Apply the earlier full-period quadrant rule only where that rule is explicitly stated. | Internal response timestamps, queue ownership, escalation events and a business-approved SLA. |

The single-page report is an executive summary of this evidence. It supports prioritizing investigation, not conclusions about verified misconduct, resolution, customer satisfaction or causal impact. Company comparisons remain unnormalized complaint counts and complaint-composition shares.

### Reproducibility and handoff

- Main report: `output/wallet_executive_overview.pbix`; editable project: `output/wallet_executive_overview.pbip` with its adjacent folders.
- Clean dashboard export: `output/pdf/wallet_executive_overview.pdf`.
- Detailed guide: `output/pdf/wallet_executive_overview_guide.pdf`.
- Additional SQL for section 14: `sql/main_eda_executive_alignment.sql`.
- The main Colab notebook keeps its existing URL. This update adds evidence to the main EDA; the earlier standalone validation notebook remains a supporting artifact.
- Run every cell from a fresh session. Scope, identifier, monthly, company, issue, response and denominator checks must pass before using the findings.
''')

assert [c.source for c in nb.cells if c.cell_type=='code'][:len(old_code)]==old_code
(ROOT/'sql/main_eda_executive_alignment.sql').write_text('\n\n'.join(sql),encoding='utf-8')
nbf.write(nb,PATH)
print('Prepared main EDA:',len(nb.cells),'cells;',sum(c.cell_type=='code' for c in nb.cells),'code cells.')
print('Preserved prior code cells:',len(old_code))

if '--prepare-only' not in sys.argv:
    if sys.platform=='win32':asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    profile=ROOT/'tmp/jupyter-main-eda'
    profile.mkdir(parents=True,exist_ok=True)
    os.environ['IPYTHONDIR']=str(profile)
    from nbclient import NotebookClient
    NotebookClient(nb,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute()
    nbf.write(nb,PATH)
    cc=[c for c in nb.cells if c.cell_type=='code']
    assert all(c.execution_count is not None for c in cc)
    assert not any(o.get('output_type')=='error' for c in cc for o in c.outputs)
    proof={'previous_code_cells_preserved':len(old_code),'executed_code_cells':len(cc),'cell_errors':0,'sha256':hashlib.sha256(PATH.read_bytes()).hexdigest(),'execution_method':'Fresh local Python kernel via nbclient; outputs saved. Not a Colab menu click.'}
    (ROOT/'output/main_eda_executive_update_validation.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
    print('Fresh-kernel main EDA run completed:',json.dumps(proof))
