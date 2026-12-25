"""Validate the saved decision views and build the screenshot guide addendum."""
from pathlib import Path
import json
import re
import hashlib
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Preformatted, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / 'data/raw/digital_wallet_2024_2025.csv', dtype=str)
df['month'] = df['Date received'].str[:7]
late = df['Timely response?'].eq('No')
known = df['Timely response?'].isin(['Yes', 'No'])
monthly = df.groupby('month').size()
issues = df.assign(late=late, known=known).groupby('Issue').agg(volume=('Complaint ID', 'size'), late=('late', 'sum'), known=('known', 'sum'))
issues['late_rate'] = issues.late / issues.known
block = df.Company.eq('Block, Inc.')
leading = df.Issue.eq('Unauthorized transactions or other transaction problem')
pair = df[df.month.isin(['2024-12', '2025-01'])].groupby(['Company', 'Issue', 'month']).size().unstack(fill_value=0)
pair['net'] = pair['2025-01'] - pair['2024-12']
pair = pair.sort_values(['net', 'Company', 'Issue'], ascending=[False, True, True])
checks = {
    'total': len(df), 'unique_ids': df['Complaint ID'].nunique(),
    '2024': int(monthly.loc['2024-01':'2024-12'].sum()),
    '2025': int(monthly.loc['2025-01':'2025-12'].sum()),
    'annual_change_pct': 100 * (17150 / 5913 - 1),
    'timely_pct': 100 * df['Timely response?'].eq('Yes').sum() / known.sum(),
    'late_count': int(late.sum()),
    'top_two_issue_late_share_pct': 100 * issues.late.nlargest(2).sum() / late.sum(),
    'block_overall_share_pct': 100 * block.sum() / len(df),
    'block_leading_full_extract_share_pct': 100 * (block & leading).sum() / len(df),
    'dec_2024': int(monthly['2024-12']), 'jan_2025': int(monthly['2025-01']),
    'spike_net': int(pair.net.sum()),
    'spike_top_two_pairs_net': int(pair.net.head(2).sum()),
    'spike_top_two_pairs_share_pct': 100 * pair.net.head(2).sum() / pair.net.sum(),
    'monthly_mean': float(monthly.mean()),
    'issue_volume_mean': float(issues.volume.mean()),
    'issue_rate_unweighted_mean': float(issues.late_rate.mean()),
}
assert checks['total'] == checks['unique_ids'] == 23063
assert checks['late_count'] == 566 and checks['spike_net'] == 2823
assert checks['2024'] == 5913 and checks['2025'] == 17150
priority = issues[(issues.volume >= issues.volume.mean()) & (issues.late_rate >= issues.late_rate.mean())]
assert priority.index.tolist() == ['Trouble accessing funds in your mobile or digital wallet']
assert int(priority.iloc[0].volume) == 4404 and int(priority.iloc[0].late) == 151
nb_path = ROOT / 'notebooks/digital_wallet_eda_decision_verified.ipynb'
nb = json.loads(nb_path.read_text(encoding='utf-8'))
code_cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
assert len(code_cells) == 23
assert all(c.get('execution_count') is not None for c in code_cells)
assert not any(o['output_type'] == 'error' for c in code_cells for o in c['outputs'])
checks['notebook_executed_cells'] = 23
checks['notebook_execution_errors'] = 0
checks['notebook_sha256'] = hashlib.sha256(nb_path.read_bytes()).hexdigest()
checks['csv_sha256'] = hashlib.sha256((ROOT / 'data/raw/digital_wallet_2024_2025.csv').read_bytes()).hexdigest()
checks['execution_method'] = 'Fresh local Python kernel via nbclient; outputs saved and uploaded to the existing Colab file. Not a Colab menu click.'
out = ROOT / 'output'
(out / 'decision_upgrade_validation.json').write_text(json.dumps(checks, indent=2), encoding='utf-8')
issues.to_csv(out / 'decision_issue_priorities.csv')
pair.to_csv(out / 'decision_spike_company_issue.csv')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='GuideBody', fontName='Helvetica', fontSize=10, leading=14, spaceAfter=9))
styles.add(ParagraphStyle(name='GuideCode', fontName='Courier', fontSize=7.2, leading=10, spaceAfter=10, backColor=colors.HexColor('#F1F5F9'), borderPadding=7))
story = []
def p(s): story.append(Paragraph(escape(s), styles['GuideBody']))
def h(s): story.append(Paragraph(escape(s), styles['Heading1']))
def section(title):
    if story: story.append(PageBreak())
    h(title)
def steps(items):
    for i, item in enumerate(items, 1): p(f'{i}. {item}')
def screenshot(name):
    path = out / 'screenshots' / name
    assert path.exists(), path
    story.append(Image(str(path), width=499, height=265))
    story.append(Spacer(1, 12))

section('Decision dashboard | Upgrade record and follow-along addendum')
p('Open output/wallet_operations_final.pbip. Keep its adjacent .Report and .SemanticModel folders together. The report uses the original CSV in data/raw. This guide supplements the earlier import and date-model guide.')
p('Implementation record: the saved PBIP report definitions and TMDL model were edited directly, then opened and checked in Power BI Desktop. The following manual steps show where to reproduce each function. They are not a claim that every edit was performed through a ribbon button.')
p('Three decision pages: Overview, Trends and Responses. Company Comparison remains as a supporting page. No removed 44.4% card was restored. Existing Q5-Q10 query source was preserved.')
p('Verified population: 23,063 unique published wallet complaints received in 2024-2025. Source snapshot: December 7, 2026. Complaint counts are not per-user or per-transaction rates. Timely response does not establish resolution. Complaints are allegations.')
p('The 98% timely-response benchmark is illustrative. It is not an agreed internal SLA or a CFPB threshold. The priority quadrant instead uses full-period means across the nine issue categories.')
p('Notebook verification: 23 code cells executed without errors in a fresh local Python kernel. Saved outputs were uploaded to the existing Colab notebook. This was the local equivalent of Restart & Run All, not a click on that Colab menu.')
p('Notebook: https://colab.research.google.com/drive/1ZrIz5xitQVeHX7-hDbMGQgxJsyEb4bZJ')
p('Validation files: decision_upgrade_validation.json, decision_issue_priorities.csv and decision_spike_company_issue.csv in output/. These derive from the current CSV.')

section('1 | Overview: inspect the result')
screenshot('12-overview-decision-upgrade.jpg')
p('Total complaints: 23,063. Calendar 2025 has 17,150 complaints versus 5,913 in 2024, a 190.04% increase. This subtitle always compares those two years.')
p('Timely response: 97.55%, below the illustrative 98% target. Late responses: 566. The two issues with the most late responses contribute 304 / 566 = 53.71%.')
p('The leading issue has 7,418 complaints, or 32.16% of the extract. Block, Inc. has 8,723, or 37.82%. Gray bars provide the baseline, while teal identifies each chart leader.')
p('Denominators differ: Block overall share is 8,723 / 23,063 = 37.82%. Block plus the leading issue is 3,291 / 23,063 = 14.27% of the full extract. Within Block, that issue is 3,291 / 8,723 = 37.73%.')

section('2 | Overview: manual functions and locations')
steps([
 'Select Report view using the chart icon on the left. Select the Overview tab along the bottom.',
 'In the right Data pane, expand Complaints. Right-click Complaints and choose New measure. Existing formulas are in output/wallet_operations_final.SemanticModel/definition/tables/Complaints.tmdl. Use the exact table and column names there.',
 'For the three main cards, use Total Complaints, Timely Response % and Late Complaints. In Measure tools, format the percentage to two decimal places. Format count measures as whole numbers.',
 'Add a card below each main card. Assign Annual Comparison Note, Illustrative SLA Note and Late Concentration Note respectively. These text measures provide context without changing the KPI denominator.',
 'Select the issue bar chart. Under Visualizations > Build visual, assign Complaints[Issue] to Y-axis and Total Complaints to X-axis. Sort descending by Total Complaints using the visual header menu.',
 'Select the company bar chart. Assign Complaints[Company] to Y-axis and Total Complaints to X-axis. Under Filters on this visual, open Company, choose Top N, enter Top 5, put Total Complaints in By value, and apply the filter.',
 'For either chart, open Format visual (paintbrush). Under General > Title, use the fx control to format the title from Issue Driver Title or Company Driver Title.',
 'Under Format visual > Visual, inspect Bars/Colors. Use the color fx control and choose Field value. Select Issue Bar Color or Company Bar Color. Apply it to each category. A single default color expression will color the whole chart instead.',
 'Under Build visual > Tooltips, add Total Complaints, Late Complaints, Late Response Rate and Point Share of Complaints. The share denominator removes issue and company filters but retains date context.',
 'Use Insert > Text box for the company-count disclaimer and the illustrative benchmark disclosure. Keep the Year slicer and verify the subtitle meanings after a year selection. Press Ctrl+S.'
])

section('3 | Trends: inspect the spike decomposition')
screenshot('13-trends-decision-upgrade.jpg')
p('December 2024 has 632 complaints. January 2025 has 3,455. The net increase is 2,823, or 446.68%. Block contributes +638 for Unauthorized transactions or other transaction problem and +423 for Fraud or scam. These two company-issue pairs explain 37.58% of the net increase.')
p('The waterfall shows the five largest pair contributions and a remainder that includes every other pair, including negative changes. All six contributions sum to 2,823. The remaining-pairs contribution is 891.')
p('The monthly reference line is 960.96, the arithmetic mean of all 24 months. It provides descriptive context. It does not establish seasonality, statistical significance or the cause of the increase.')
p('The Trends page intentionally shows the fixed full 2024-2025 period. Its decomposition compares December 2024 with January 2025. It is not controlled by a Year slicer.')

section('4 | Trends: manual functions and locations')
steps([
 'Select the Trends tab. Select the line chart. In Build visual, use DateTable[YearMonth] on X-axis and Total Complaints on Y-axis. Keep YearMonth sorted by DateTable[YearMonthSort].',
 'With the line chart selected, open Analytics (the magnifying-glass chart icon next to Format visual). Add a Y-axis constant/reference line at 960.9583333333334. Set its label to 24-month mean and use a dashed neutral line.',
 'Use Insert > Text box for the spike callout. Enter the exact month totals, net-change percentage and top two pair contributions from notebook Q11 and section 13. Do not call these verified causes.',
 'The existing disconnected SpikeDrivers calculated table contains Driver, Company, Issue, DecCount, JanCount, NetChange and SortOrder. Locate it in the Data pane. Its saved definition is tables/SpikeDrivers.tmdl. Do not create a relationship to Complaints.',
 'To reproduce the table, use Modeling > New table and its DATATABLE expression from SpikeDrivers.tmdl. Keep each source issue label exactly as written. This table is a fixed-period summary, not a live filtered complaint table.',
 'Select a Waterfall chart in Visualizations. Put SpikeDrivers[Driver] in Category and Net Complaint Change in Y-axis. Keep Driver sorted by SortOrder. Include all six rows rather than only positive top contributors.',
 'Add Company, Issue, December Complaints and January Complaints to the waterfall Tooltips well. Set an explicit title with net increase = 2,823.',
 'Check the total bar equals 2,823. Check that the first pair is +638 and the second is +423. Verify that every value exists in the notebook output. Press Ctrl+S.'
])

section('5 | Responses: inspect the priority rule')
screenshot('14-responses-decision-upgrade.jpg')
p('X-axis: complaint volume. Y-axis: late response rate, calculated as No / (Yes + No). Each point is an issue. The full extract has no unknown timely statuses, so the known-status denominator equals volume here.')
p('The vertical line is the mean issue volume, 2,562.56. The horizontal line is the unweighted mean of the nine issue late rates, 2.75%. This differs from the complaint-weighted overall late rate of 2.45%.')
p('Priority #1 means above both full-period issue means. Fund-access complaints meet this rule with 4,404 complaints and 151 late responses (3.43%). These baselines stay fixed when Year is filtered. The point positions and highlight recalculate.')
p('The response mix retains explanation, monetary relief, non-monetary relief and Untimely response as distinct recorded categories. The 33 Untimely response outcomes are not the same variable as the 566 No timely-status records. An explanation is not proof that the complaint is unresolved or resolved.')

section('6 | Responses: manual functions and locations')
steps([
 'Select Responses. Under Data > Complaints, inspect Late Complaints and Late Response Rate. Use their saved DAX formulas, not a renamed response-outcome column.',
 'Select a Scatter chart in Visualizations. In Build visual, place Complaints[Issue] in the point Category/Values well, Total Complaints on X-axis and Late Response Rate on Y-axis. The point category well can be labeled Values in this Desktop version.',
 'Add Total Complaints, Late Complaints, Late Response Rate and Point Share of Complaints to Tooltips. Format Late Response Rate as a percentage with two decimal places.',
 'Open Analytics for the selected scatter chart. Add an X-axis reference line at 2562.555555555556. Add a Y-axis reference line at 0.027515117140841882. Use labels that say full-period issue mean. Display the Y value as a percentage.',
 'Under Format visual > Visual > Markers/Colors, use fx with Field value = Complaints[Priority Color]. Apply it per point. The top-right point should be teal, while the remaining points are gray in the full-period view.',
 'Use Insert > Text box below the chart to state the rule and fixed baseline period. State the fund-access count and rate as full-period context. Do not replace the rule with an internal SLA.',
 'For the response mix, select 100% stacked bar chart. Use Complaints[Issue] on Y-axis, Total Complaints on X-axis and Complaints[Company response to consumer] in Legend. Sort descending by volume. Use the chart scrollbar to inspect the smaller categories.',
 'Use a slicer with DateTable[Year]. In Format visual, use a list or dropdown style rather than a continuous numeric slider. This page filters independently. Trends remains fixed to its stated period.',
 'Clear the year selection to All. Confirm 23,063 complaints, 566 late and 97.55% timely. Compare the highlighted issue with notebook section 13. Press Ctrl+S.'
])

section('7 | Saved model formulas and validation')
p('The next pages reproduce the current new measure expressions from the saved model. In Desktop, select a measure in the Data pane to inspect its formula bar. To create one, right-click Complaints > New measure. Do not use New column.')
p('For validation, compare the full-period cards, chart categories, waterfall total and quadrant values with notebook section 13. Q11 provides all company-issue spike contributions. Q12 supports the volume/rate exploration.')
p('To repeat execution in Colab yourself, open Runtime > Restart session and run all (the exact wording can vary). Grant only the data access that you intend. If the CSV is absent, the notebook loader asks you to upload it. Wait until all cells finish and then save the notebook.')
p('The existing notebook was already verified through a fresh local kernel. Its saved outputs contain 23 completed code cells and zero error outputs. Existing Q5-Q10 source cells were not rewritten for this upgrade.')
tmdl = (out / 'wallet_operations_final.SemanticModel/definition/tables/Complaints.tmdl').read_text(encoding='utf-8')
matches = re.findall(r"\tmeasure '([^']+)' =([^\n]*(?:\n(?!\t(?:measure|column|partition|annotation)\b).*)*)", tmdl)
new = False
for name, body in matches:
    if name == 'Annual Comparison Note': new = True
    if not new: continue
    body = re.split(r'\n\t\t(?:formatString:|lineageTag:)', body)[0].strip()
    body = re.sub(r'\n\t+', '\n', body)
    wrapped = []
    import textwrap
    for line in (name + ' =\n' + body).splitlines():
        wrapped.extend(textwrap.wrap(line, width=98, subsequent_indent='    ', break_long_words=False, break_on_hyphens=False) or [''])
    story.append(KeepTogether([Paragraph(escape(name), styles['Heading2']), Preformatted('\n'.join(wrapped), styles['GuideCode'])]))

def footer(canvas, doc):
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#64748B'))
    canvas.drawString(48, 28, 'Wallet operations | Decision dashboard upgrade | Source snapshot: Dec 7, 2026')
    canvas.drawRightString(547, 28, str(doc.page))

pdf = out / 'pdf/power_bi_decision_upgrade_guide.pdf'
SimpleDocTemplate(str(pdf), pagesize=(595,842), leftMargin=48,rightMargin=48,topMargin=44,bottomMargin=48).build(story,onFirstPage=footer,onLaterPages=footer)
print(json.dumps(checks, indent=2))
print(pdf)
