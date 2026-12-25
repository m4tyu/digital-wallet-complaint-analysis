import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'notebooks/remediation_before.ipynb'
nb = json.loads(path.read_text(encoding='utf-8'))

def cell(kind, text):
    result = dict(cell_type=kind, metadata={}, source=text.splitlines(True))
    if kind == 'code':
        result.update(outputs=[], execution_count=None)
    return result

# Preserve Colab upload behavior while allowing the identical cells to run locally.
loader = next(c for c in nb['cells'] if c['cell_type'] == 'code' and 'files.upload()' in ''.join(c['source']))
source = ''.join(loader['source'])
start = source.index('from google.colab import files')
end = source.index('df = pd.read_csv')
source = source[:start] + '''
filename = 'digital_wallet_2024_2025.csv'
candidates = [Path('/content') / filename, Path(filename),
              Path('data/raw') / filename, Path('../data/raw') / filename]
file_path = next((p for p in candidates if p.exists()), None)
if file_path is None:
    try:
        from google.colab import files
    except ImportError as exc:
        raise FileNotFoundError('Place the project CSV in data/raw or beside the notebook.') from exc
    uploaded = files.upload()
    if filename not in uploaded:
        raise FileNotFoundError(f'Upload {filename}.')
    file_path = Path('/content') / filename
    file_path.write_bytes(uploaded[filename])

''' + source[end:]
loader['source'] = source.splitlines(True)

sql = '''WITH breakdown AS (
    SELECT company, issue,
        COUNT(*) FILTER (WHERE date_received >= DATE '2024-12-01'
                          AND date_received < DATE '2025-01-01') AS dec_2024,
        COUNT(*) FILTER (WHERE date_received >= DATE '2025-01-01'
                          AND date_received < DATE '2025-02-01') AS jan_2025
    FROM digital_wallet_2024_2025
    WHERE date_received >= DATE '2024-12-01'
      AND date_received < DATE '2025-02-01'
    GROUP BY company, issue
)
SELECT company, issue, dec_2024, jan_2025,
       jan_2025 - dec_2024 AS net_change,
       ROUND(100.0 * (jan_2025 - dec_2024) / 2823, 2) AS share_of_net_increase_pct
FROM breakdown
ORDER BY net_change DESC, company, issue;'''
(ROOT / 'sql/11_january_spike_decomposition.sql').write_text(sql, encoding='utf-8')
nb['cells'] += [
cell('markdown', '''## 11. January 2025 spike decomposition

Compare December 2024 with January 2025 by exact company and issue labels. Each row represents one company–issue pair. The net change includes positive and negative contributors. The share denominator is the full 2,823-complaint increase, not only the top rows.
'''),
cell('code', 'q11 = """\n' + sql + '\n"""\nr11 = con.sql(q11).df()\n'
'''assert int(r11.dec_2024.sum()) == 632
assert int(r11.jan_2025.sum()) == 3455
assert int(r11.net_change.sum()) == 2823
display(r11.head(15))
print('All-pair totals:', r11[['dec_2024', 'jan_2025', 'net_change']].sum().to_dict())
company_spike = r11.groupby('company')[['dec_2024', 'jan_2025', 'net_change']].sum().sort_values('net_change', ascending=False)
display(company_spike.head(10))
top = r11.head(8).copy()
top['pair'] = top.company + ' | ' + top.issue
top.set_index('pair').net_change.sort_values().plot.barh(figsize=(12, 6))
plt.xlabel('Additional complaints in January 2025 versus December 2024')
plt.title('Largest company–issue contributors to the January increase')
plt.tight_layout()
plt.show()
'''),
cell('markdown', '''### Finding and recommended action

Volume rose by 2,823 complaints, from 632 to 3,455 (+446.68%). Block's “Unauthorized transactions or other transaction problem” rose from 41 to 679 (+638). Block's “Fraud or scam” rose from 52 to 475 (+423). Together these pairs account for 37.58% of the net increase. Across all issues, Block contributed +1,389 and Early Warning Services, LLC +982, together 83.99% of the net increase.

Assign the operations analyst and dispute-handling lead a targeted review of January complaint handling for these company–issue cohorts. Compare receipt patterns, routing, response categories and response timeliness with December. Request internal incident and submission-channel evidence before attributing the increase to a specific operational cause. Track whether the cohorts remain elevated in later months.
'''),
cell('markdown', '''## 12. Operational prioritization by volume and late response rate

Each point represents one issue. X is complaint count. Y is No divided by Yes plus No for Timely response?. Unknown statuses remain separately visible. Late response count provides workload context. Position supports investigation triage and does not establish complaint severity or successful resolution.
'''),
cell('code', '''q12 = """
SELECT issue, COUNT(*) AS complaint_count,
       COUNT(*) FILTER (WHERE timely_response = 'Yes') AS timely_count,
       COUNT(*) FILTER (WHERE timely_response = 'No') AS late_count,
       COUNT(*) - COUNT(*) FILTER (WHERE timely_response IN ('Yes', 'No')) AS unknown_count,
       ROUND(100.0 * COUNT(*) FILTER (WHERE timely_response = 'No') /
             NULLIF(COUNT(*) FILTER (WHERE timely_response IN ('Yes', 'No')), 0), 2)
             AS late_response_rate_pct
FROM digital_wallet_2024_2025
GROUP BY issue
ORDER BY late_count DESC, complaint_count DESC, issue;
"""
r12 = con.sql(q12).df()
assert r12.complaint_count.sum() == 23063
assert r12.late_count.sum() == 566
assert r12.unknown_count.sum() == 0
display(r12)
fig, ax = plt.subplots(figsize=(12, 7))
ax.scatter(r12.complaint_count, r12.late_response_rate_pct, color='#147D92', s=70)
for number, row in enumerate(r12.itertuples(), 1):
    ax.annotate(str(number), (row.complaint_count, row.late_response_rate_pct), xytext=(6, 5), textcoords='offset points')
ax.set_xlabel('Complaint count')
ax.set_ylabel('Late response rate among known statuses (%)')
ax.set_title('Issue prioritization: volume and late response rate')
ax.set_ylim(bottom=0)
ax.grid(alpha=.2)
plt.tight_layout()
plt.show()
legend = r12[['issue']].copy()
legend.insert(0, 'point_number', range(1, len(legend) + 1))
display(legend)
'''),
cell('markdown', '''### Finding and recommended action

The leading issue has 7,418 complaints and 153 late responses (2.06%). “Trouble accessing funds in your mobile or digital wallet” has 4,404 complaints and 151 late responses (3.43%). Together these categories account for 304 of 566 late responses (53.71%). “Problem adding money” has a higher late rate (4.00%) but only 11 late responses among 275 complaints.

Prioritize a review of response assignment, escalation and follow-up for the leading issue and fund-access complaints. These two cohorts offer the largest combined late-response workload in this extract. Investigate the smaller adding-money cohort as a secondary focused review. Use internal case evidence to identify workflow changes and monitor late counts alongside rates after any intervention.
'''),
cell('code', '''# End-to-end reconciliation after a fresh-kernel run.
assert len(df) == df.complaint_id.nunique() == 23063
assert r11.net_change.sum() == 2823
assert r12.late_count.sum() == 566
print('Fresh-run validation passed: 23,063 complaints; spike +2,823; late responses 566.')
''')]
for c in nb['cells']:
    if c['cell_type'] == 'code':
        c['outputs'] = []
        c['execution_count'] = None
        c['metadata'] = {k: v for k, v in c.get('metadata', {}).items() if k not in ('executionInfo', 'outputId')}
nb['metadata']['kernelspec'] = {'name':'python3','display_name':'Python 3','language':'python'}
(ROOT / 'notebooks/digital_wallet_eda_verified.ipynb').write_text(json.dumps(nb, indent=2), encoding='utf-8')
print('Prepared scoped additions and execution-ready notebook.')
