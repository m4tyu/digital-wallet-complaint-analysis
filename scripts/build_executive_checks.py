"""Create and execute SQL parity checks for the independent executive report."""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT=Path(__file__).resolve().parents[1]
nb=nbf.v4.new_notebook()
cells=[]
def md(s):cells.append(nbf.v4.new_markdown_cell(s))
def code(s):cells.append(nbf.v4.new_code_cell(s))
md('''# Digital Wallet Executive Overview - SQL Validation Supplement

This supplement supports `output/wallet_executive_overview.pbip`, a separate single-page report. It does not replace the main EDA notebook. The population remains the 23,063 published CFPB wallet complaints received in 2024-2025, from the December 7, 2026 snapshot.

**Decision:** Which complaint issues and companies require Customer Operations investigation first?

The dashboard combines complaint volume, concentration, monthly history, timeliness and recorded response outcomes. It does not infer resolution duration, resolution status, litigation or customer-normalized rates.

## Fields used

| CSV field | Type in this check | Purpose |
|---|---|---|
| Complaint ID | Text | Complaint identifier; verify uniqueness before row counts |
| Date received | Source timestamp text | Group by its source calendar year/month |
| Company | Text | Company concentration and distinct company count |
| Issue | Text | Issue volume and share |
| Timely response? | Text: Yes/No | Timely and late counts, with known-status denominator |
| Company response to consumer | Text | Four recorded response categories |

Power BI adds `Issue Wrapped` for display only. Removing its line breaks reproduces the original Issue value exactly. It is not an additional complaint classification.

Each section states the business question, denominator, query approach, SQL, checks and interpretation. Tables use exact CSV labels, including spaces and punctuation.''')
code('''from pathlib import Path
import pandas as pd
import duckdb

name = 'digital_wallet_2024_2025.csv'
candidates = [Path('data/raw') / name, Path('../data/raw') / name, Path('/content') / name, Path(name)]
file_path = next((p for p in candidates if p.exists()), None)
if file_path is None:
    from google.colab import files
    uploaded = files.upload()
    file_path = Path(next(p for p in uploaded if p.lower().endswith('.csv')))
df = pd.read_csv(file_path, dtype=str)
con = duckdb.connect()
con.register('complaints', df)
assert len(df) == df['Complaint ID'].nunique() == 23063
assert df['Sub-product'].unique().tolist() == ['Mobile or digital wallet']
print('Validated source rows and unique complaint IDs:', len(df))''')

queries=[
('1. Population and coverage', '''Which records does the report describe? One row must represent one unique complaint. The output verifies counts, distinct companies/issues, calendar dates and all 24 months. Grouping is unnecessary for this one-row profile.''', '''SELECT COUNT(*) AS complaints,
       COUNT(DISTINCT "Complaint ID") AS unique_ids,
       COUNT(DISTINCT "Company") AS companies,
       COUNT(DISTINCT "Issue") AS issues,
       MIN(LEFT("Date received",10)) AS first_date,
       MAX(LEFT("Date received",10)) AS last_date,
       COUNT(DISTINCT LEFT("Date received",7)) AS months
FROM complaints;''', '''assert r1.loc[0,'complaints'] == r1.loc[0,'unique_ids'] == 23063
assert r1.loc[0,'companies'] == 264 and r1.loc[0,'issues'] == 9
assert r1.loc[0,'months'] == 24''', 'There are 264 distinct reported companies in this extract. This is not a count of all wallet providers or a market-coverage estimate.'),
('2. Annual volume and response performance', '''How did volume and response performance differ between 2024 and 2025? Each row is one received year. Timely and late rates divide by Yes + No responses, rather than silently treating unknown values as late. Annual growth uses 2024 complaint volume as its denominator.''', '''SELECT LEFT("Date received",4) AS received_year,
       COUNT(*) AS complaints,
       COUNT(*) FILTER (WHERE "Timely response?"='Yes') AS timely,
       COUNT(*) FILTER (WHERE "Timely response?"='No') AS late,
       COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')) AS known_statuses,
       ROUND(100.0 * COUNT(*) FILTER (WHERE "Timely response?"='Yes') /
             NULLIF(COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')),0),2) AS timely_pct
FROM complaints GROUP BY 1 ORDER BY 1;''', '''assert r2.complaints.tolist() == [5913,17150]
assert r2.late.tolist() == [74,492]
assert r2.timely_pct.tolist() == [98.75,97.13]
growth_pct = 100 * (r2.complaints.iloc[1] / r2.complaints.iloc[0] - 1)
assert round(growth_pct,2) == 190.04
print('2025 vs 2024 volume change:', round(growth_pct,2), '%')''', 'Volume increased 190.04%. The dashboard always compares these two calendar years for this card, even when a year is selected elsewhere. The 98% target is illustrative, not an agreed SLA.'),
('3. Company concentration', '''Which companies account for the largest complaint workload? Each row is one company. First aggregate all companies, then compute the full-population denominator with a window sum, then retain the top five. Filtering before the window would incorrectly make the top five shares sum to 100%.''', '''WITH company_counts AS (
 SELECT "Company" AS company, COUNT(*) AS complaint_count
 FROM complaints GROUP BY "Company"
), totals AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total FROM company_counts
)
SELECT *, ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS share_pct
FROM totals ORDER BY complaint_count DESC, company ASC LIMIT 5;''', '''assert r3.complaint_count.tolist() == [8723,6387,1758,1008,822]
assert round(100*r3.complaint_count.sum()/23063,2) == 81.07''', 'The top five companies account for 81.07% of complaint records. Raw counts indicate workload concentration and cannot establish which company has the worst per-customer complaint rate.'),
('4. Leading issues, volume and late rate', '''Which issues combine substantial volume with response delays? One row is an issue. Complaint share uses the full extract as denominator. Late rate uses the issue-specific Yes + No count. A window sum must run before selecting the five largest issues.''', '''WITH issue_counts AS (
 SELECT "Issue" AS issue, COUNT(*) AS complaint_count,
        COUNT(*) FILTER (WHERE "Timely response?"='No') AS late_count,
        COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')) AS known_statuses
 FROM complaints GROUP BY "Issue"
), totals AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total FROM issue_counts
)
SELECT issue, complaint_count,
       ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS share_pct,
       late_count,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_rate_pct
FROM totals ORDER BY complaint_count DESC, issue ASC LIMIT 5;''', '''assert r4.complaint_count.tolist() == [7418,6784,4404,2531,871]
assert round(100*r4.complaint_count.sum()/23063,2) == 95.43
assert r4.late_rate_pct.iloc[0] == 2.06
assert r4.late_rate_pct.iloc[2] == 3.43''', 'The top five issues cover 95.43% of the extract. The leading issue has the greatest complaint workload. Fund-access complaints have a higher late rate than the leading issue. Neither is proof of the root cause or customer harm.'),
('5. Monthly history', '''When did complaint volumes change? Each row is a received month. Keeping the source YYYY-MM prefix avoids moving complaints to a different date through a local timezone conversion. A month total uses complaint rows, not company totals repeated across issues.''', '''SELECT LEFT("Date received",7) AS complaint_month,
       COUNT(*) AS monthly_complaints
FROM complaints GROUP BY 1 ORDER BY 1;''', '''assert len(r5) == 24 and r5.monthly_complaints.sum() == 23063
assert r5.set_index('complaint_month').loc['2024-12','monthly_complaints'] == 632
assert r5.set_index('complaint_month').loc['2025-01','monthly_complaints'] == 3455
assert r5.loc[r5.monthly_complaints.idxmax(),'complaint_month'] == '2025-01' ''', 'January 2025 is the largest month in the full extract. The executive trend title finds the peak within the current selection. A spike is an investigation signal, not a verified cause.'),
('6. Recorded response outcomes', '''Which response outcomes were recorded? Each row is one exact source category. The denominator is all complaint records. This is the donut distribution, not a resolved/unresolved classification.''', '''SELECT "Company response to consumer" AS response_outcome,
       COUNT(*) AS complaint_count,
       ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS share_pct
FROM complaints GROUP BY 1 ORDER BY complaint_count DESC, response_outcome;''', '''assert r6.complaint_count.tolist() == [20571,1231,1228,33]
assert r6.complaint_count.sum() == 23063
assert df['Timely response?'].eq('No').sum() == 566
assert r6.loc[r6.response_outcome.eq('Untimely response'),'complaint_count'].iloc[0] == 33''', 'Explanation is the most frequent recorded outcome. An explanation does not prove resolution or unresolved status. The 33 Untimely response outcomes and 566 No timely-status records are different fields.')]

sqls=[]
for i,(title,question,sql,checks,interpretation) in enumerate(queries,1):
 md('## '+title+'\n\n'+question+'\n\n**Expected output:** '+('one summary row.' if i==1 else 'a grouped table in the stated order.')+'\n\n**Query approach:** aggregate at the displayed grain, then apply the stated denominator and final sort.')
 code(f'q{i} = {sql!r}\nr{i} = con.sql(q{i}).df()\ndisplay(r{i})\n{checks}')
 md('**Interpretation and decision use:** '+interpretation)
 sqls.append('-- '+title+'\n'+sql)
md('''## Final report check

The source population is unchanged. The executive page uses five KPI groups, company rankings, a monthly trend, a wrapped issue table with share and late rate, a timely-response gauge, a response-outcome donut and an issue-level late-workload note.

The native Clear All Slicers button clears the three sidebar slicers. In Power BI Desktop edit mode, use Ctrl+click to activate it. A selected chart mark can also filter other visuals; click that selected mark again to remove the selection.

All computations must remain filter-aware. Counts are not exposure-normalized complaint rates. The source has no response-completion timestamp, verified resolution status or litigation field.''')
nb['cells']=cells
nb['metadata']['kernelspec']={'display_name':'Python 3','language':'python','name':'python3'}
path=ROOT/'notebooks/executive_overview_validation.ipynb'
nbf.write(nb,path)
(ROOT/'sql/executive_overview_validation.sql').write_text('\n\n'.join(sqls),encoding='utf-8')
NotebookClient(nb,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute()
nbf.write(nb,path)
assert not any(o.get('output_type')=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs)
print('Executed',sum(c.cell_type=='code' for c in nb.cells),'code cells with zero errors:',path)
