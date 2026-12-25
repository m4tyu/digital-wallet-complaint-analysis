"""Apply decision-context additions to the existing report and append notebook parity checks."""
import base64
import copy
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
report = OUT / 'wallet_operations_final.Report'
model = OUT / 'wallet_operations_final.SemanticModel'
backup = OUT / 'before_decision_upgrade'
if not backup.exists():
    backup.mkdir()
    shutil.copytree(report, backup / report.name)
    shutil.copytree(model, backup / model.name)

df = pd.read_csv(ROOT / 'data/raw/digital_wallet_2024_2025.csv', dtype=str)
df.columns = df.columns.str.lower().str.replace(r'[^a-z0-9]+', '_', regex=True).str.strip('_')
df['date_received'] = pd.to_datetime(df.date_received, utc=True).dt.tz_localize(None)
leading = 'Unauthorized transactions or other transaction problem'
issues = df.groupby('issue').agg(volume=('complaint_id', 'size'), late=('timely_response', lambda s: s.eq('No').sum()))
issues['late_rate'] = issues.late / issues.volume
xmean, ymean = issues.volume.mean(), issues.late_rate.mean()
monthly = df.groupby(df.date_received.dt.to_period('M')).size()
dec = df[df.date_received.dt.to_period('M').eq('2024-12')].groupby(['company', 'issue']).size()
jan = df[df.date_received.dt.to_period('M').eq('2025-01')].groupby(['company', 'issue']).size()
pairs = pd.concat([dec.rename('dec'), jan.rename('jan')], axis=1).fillna(0).astype(int)
pairs['net'] = pairs.jan - pairs.dec
pairs = pairs.sort_values('net', ascending=False).reset_index()
drivers = pairs.head(5).copy()
remainder = pairs.iloc[5:][['dec', 'jan', 'net']].sum()
drivers = pd.concat([drivers, pd.DataFrame([dict(company='All remaining company–issue pairs', issue='All remaining issue categories', **remainder.to_dict())])], ignore_index=True)

nb = json.loads(base64.b64decode((ROOT / 'notebooks/decision_upgrade_source.b64').read_text()))
def md(s): return dict(cell_type='markdown', metadata={}, source=s.splitlines(True))
def code(s): return dict(cell_type='code', metadata={}, source=s.splitlines(True), outputs=[], execution_count=None)
nb['cells'] += [md('''## 13. Dashboard decision context and parity checks

These outputs back the dashboard upgrades. Existing Q5–Q10 calculations remain intact. Annual comparison always compares calendar 2025 with 2024. The illustrative 98% timely-response target is a demonstration benchmark, not an agreed internal SLA or a CFPB threshold. Complaint counts do not include exposure denominators.

Quadrant boundaries use the full-period arithmetic means across the nine issue categories. They remain fixed when a year is selected, and the report labels them as full-period baselines. The monthly reference is the mean of all 24 months. It describes the data; two years and a reference line do not establish a seasonal model or prove an anomaly's cause.
'''), code('''annual = df.groupby(df.date_received.dt.year).size()
issue_context = df.groupby('issue').agg(
    complaint_count=('complaint_id', 'size'),
    late_count=('timely_response', lambda s: s.eq('No').sum()),
    known_count=('timely_response', lambda s: s.isin(['Yes', 'No']).sum())
)
issue_context['late_rate'] = issue_context.late_count / issue_context.known_count
issue_context['share_of_all_complaints'] = issue_context.complaint_count / len(df)
volume_mean = issue_context.complaint_count.mean()
rate_mean = issue_context.late_rate.mean()
issue_context['priority_1'] = (issue_context.complaint_count >= volume_mean) & (issue_context.late_rate >= rate_mean)
month_counts = df.groupby(df.date_received.dt.to_period('M')).size()
block = df.company.eq('Block, Inc.')
block_leading = block & df.issue.eq('Unauthorized transactions or other transaction problem')
top_late = issue_context.sort_values(['late_count'], ascending=False).head(2)
dashboard_context = pd.DataFrame([
    ['Total complaints', len(df)],
    ['2024 complaints', int(annual.loc[2024])],
    ['2025 complaints', int(annual.loc[2025])],
    ['2025 vs 2024 change percent', 100 * (annual.loc[2025] / annual.loc[2024] - 1)],
    ['Timely response percent', 100 * df.timely_response.eq('Yes').sum() / df.timely_response.isin(['Yes', 'No']).sum()],
    ['Illustrative timely target percent', 98.0],
    ['Late responses', int(issue_context.late_count.sum())],
    ['Top two issues share of late responses percent', 100 * top_late.late_count.sum() / issue_context.late_count.sum()],
    ['Block overall share percent', 100 * block.sum() / len(df)],
    ['Block leading issue share of full extract percent', 100 * block_leading.sum() / len(df)],
    ['Mean monthly complaints, full period', month_counts.mean()],
    ['Mean issue volume, full period', volume_mean],
    ['Mean issue late rate percent, full period', 100 * rate_mean]
], columns=['metric', 'value'])
display(dashboard_context)
display(issue_context.sort_values('late_count', ascending=False))
assert int(block.sum()) == 8723
assert int(block_leading.sum()) == 3291
assert int(top_late.late_count.sum()) == 304
assert issue_context.query('priority_1').index.tolist() == ['Trouble accessing funds in your mobile or digital wallet']
print('Priority #1 under full-period issue means: fund-access complaints, 4,404 volume and 151 late (3.43%).')
'''), code('''# Match the six rows shown in the spike waterfall, including all remaining pairs.
spike_display = r11.head(5)[['company', 'issue', 'dec_2024', 'jan_2025', 'net_change']].copy()
remaining = r11.iloc[5:][['dec_2024', 'jan_2025', 'net_change']].sum()
spike_display.loc[len(spike_display)] = ['All remaining company–issue pairs', 'All remaining issue categories', *remaining.tolist()]
display(spike_display)
assert spike_display.dec_2024.sum() == 632
assert spike_display.jan_2025.sum() == 3455
assert spike_display.net_change.sum() == 2823
print('Top two pairs share of net increase:', round(100 * r11.head(2).net_change.sum() / 2823, 2))
'''), md('''### Decision use

Use the fund-access cohort as Priority #1 for response-workflow review under the stated volume/rate quadrant rule. It combines 4,404 complaints with a 3.43% late rate. Also retain the leading issue in the workload review because it has 153 late responses even though its late rate is below the unweighted issue mean.

Review January 2025 Block and Early Warning Services cohorts with the operations owner. The decomposition identifies complaint-volume contributors, not verified root causes. Response types describe recorded actions and cannot establish unresolved cases or consumer satisfaction. Monetary and non-monetary relief remain distinct categories.
''')]
for c in nb['cells']:
    if c['cell_type'] == 'code': c.update(outputs=[], execution_count=None)
(ROOT / 'notebooks/digital_wallet_eda_decision_verified.ipynb').write_text(json.dumps(nb, indent=2), encoding='utf-8')

# New measures reference the existing source-column names, with no aliases in the model.
measures = {
'Annual Comparison Note': '''VAR Y24 = CALCULATE([Total Complaints], REMOVEFILTERS(DateTable), DateTable[Year] = 2024)
VAR Y25 = CALCULATE([Total Complaints], REMOVEFILTERS(DateTable), DateTable[Year] = 2025)
RETURN "2025 vs 2024: " & FORMAT(DIVIDE(Y25-Y24,Y24), "+0.00%;-0.00%;0.00%")''',
'Illustrative SLA Note': '''IF([Timely Response %] >= 0.98, "Meets illustrative 98% target", "Below illustrative 98% target")''',
'Late Concentration Note': '''VAR TopIssues = TOPN(2, ALLSELECTED(Complaints[Issue]), [Late Complaints], DESC, Complaints[Issue], ASC)
RETURN "Top 2 issues: " & FORMAT(DIVIDE(SUMX(TopIssues,[Late Complaints]),[Late Complaints]),"0.00%") & " of late responses"''',
'Issue Share of Complaints': '''DIVIDE([Total Complaints], CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Issue])))''',
'Company Share of Complaints': '''DIVIDE([Total Complaints], CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Company])))''',
'Point Share of Complaints': '''DIVIDE([Total Complaints], CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Company]), REMOVEFILTERS(Complaints[Issue])))''',
'Company Bar Color': '''VAR Leaders = TOPN(1, ALLSELECTED(Complaints[Company]), [Total Complaints], DESC, Complaints[Company], ASC)
RETURN IF(SELECTEDVALUE(Complaints[Company]) IN Leaders, "#147D92", "#B8C1CB")''',
'Issue Bar Color': '''VAR Leaders = TOPN(1, ALLSELECTED(Complaints[Issue]), [Total Complaints], DESC, Complaints[Issue], ASC)
RETURN IF(SELECTEDVALUE(Complaints[Issue]) IN Leaders, "#147D92", "#B8C1CB")''',
'Priority Color': '''IF([Total Complaints] >= 2562.555555555556 && [Late Response Rate] >= 0.027515117140841882, "#147D92", "#B8C1CB")''',
'Company Driver Title': '''VAR Leaders = TOPN(1, ALLSELECTED(Complaints[Company]), [Total Complaints], DESC, Complaints[Company], ASC)
VAR N = SUMX(Leaders,[Total Complaints])
VAR Denom = CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Company]))
RETURN CONCATENATEX(Leaders,Complaints[Company],"") & ": " & FORMAT(DIVIDE(N,Denom),"0.00%") & " of complaints | Review volume"''',
'Issue Driver Title': '''VAR Leaders = TOPN(1, ALLSELECTED(Complaints[Issue]), [Total Complaints], DESC, Complaints[Issue], ASC)
RETURN "Leading issue: " & FORMAT(DIVIDE(SUMX(Leaders,[Total Complaints]),CALCULATE([Total Complaints],REMOVEFILTERS(Complaints[Issue]))),"0.00%") & " of complaints | Start investigation"''',
}
model_file = model / 'definition/tables/Complaints.tmdl'
source = model_file.read_text(encoding='utf-8-sig')
addition = ''
for name, formula in measures.items():
    if f"measure '{name}'" in source: continue
    addition += f"\n\tmeasure '{name}' =\n" + '\n'.join('\t\t\t'+line for line in formula.splitlines()) + '\n'
    if 'Share of Complaints' in name: addition += '\t\tformatString: 0.00%\n'
source = source.replace("\n\tcolumn 'Date received'", addition + "\n\tcolumn 'Date received'", 1)
model_file.write_text(source, encoding='utf-8')
# Static two-month decomposition remains independent of the Year slicer.
rows=[]
for i,row in drivers.iterrows():
    company=row.company
    label = f'{company} | {row.issue}'
    esc=lambda x:'"'+str(x).replace('"','""')+'"'
    rows.append('{'+', '.join([str(i+1),esc(label),esc(company),esc(row.issue),str(int(row.dec)),str(int(row.jan)),str(int(row.net))])+'}')
table = '''table SpikeDrivers
\tcolumn SortOrder
\t\tdataType: int64
\t\tsourceColumn: [SortOrder]
\tcolumn Driver
\t\tdataType: string
\t\tsourceColumn: [Driver]
\t\tsortByColumn: SortOrder
\tcolumn Company
\t\tdataType: string
\t\tsourceColumn: [Company]
\tcolumn Issue
\t\tdataType: string
\t\tsourceColumn: [Issue]
\tcolumn DecCount
\t\tdataType: int64
\t\tsourceColumn: [DecCount]
\tcolumn JanCount
\t\tdataType: int64
\t\tsourceColumn: [JanCount]
\tcolumn NetChange
\t\tdataType: int64
\t\tsourceColumn: [NetChange]
\tmeasure 'Net Complaint Change' = SUM(SpikeDrivers[NetChange])
\t\tformatString: #,0
\tmeasure 'December Complaints' = SUM(SpikeDrivers[DecCount])
\tmeasure 'January Complaints' = SUM(SpikeDrivers[JanCount])
\tpartition SpikeDrivers = calculated
\t\tmode: import
\t\tsource = DATATABLE("SortOrder", INTEGER, "Driver", STRING, "Company", STRING, "Issue", STRING, "DecCount", INTEGER, "JanCount", INTEGER, "NetChange", INTEGER, {ROWS})
'''.replace('{ROWS}', '{'+', '.join(rows)+'}')
(model / 'definition/tables/SpikeDrivers.tmdl').write_text(table, encoding='utf-8')

pages=report/'definition/pages'
overview=pages/'78a653e2244d8e78e5ed';responses=pages/'2ce4cee11949bb060a4c';trends=pages/'trendsdecision'
trends.mkdir(exist_ok=True)
def load(p):return json.loads(p.read_text())
def lit(v):return {'expr':{'Literal':{'Value':v}}}
def fld(p,measure=True,entity='Complaints'):return {('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Entity':entity}},'Property':p}}
def proj(p,measure=True,entity='Complaints'):return {'field':fld(p,measure,entity),'queryRef':entity+'.'+p,'nativeQueryRef':p}
def props(**v):return [{'properties':{k:lit(x) for k,x in v.items()}}]
def save(d,page):
    p=page/'visuals'/d['name']/'visual.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2))
schema=load(next(overview.glob('visuals/*/visual.json')))['$schema']
def textbox(page,name,text,x,y,w,h,size=12):
    d={'$schema':schema,'name':name,'position':dict(x=x,y=y,z=9000,width=w,height=h),'visual':{'visualType':'textbox','objects':{'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':text,'textStyle':{'fontSize':f'{size}pt','fontFamily':'Segoe UI','color':'#233B59'}}]}]}}]},'drillFilterOtherVisuals':True}}
    save(d,page)
def tooltips(d):d['visual']['query']['queryState']['Tooltips']={'projections':[proj(p) for p in ['Total Complaints','Late Complaints','Late Response Rate','Point Share of Complaints']]}
def reference(name,value,color='#64748B'):
    return [{'selector':{'id':'0'},'properties':{'show':lit('true'),'value':lit(str(value)+'D'),'lineColor':{'solid':{'color':lit("'"+color+"'")}},'style':lit("'dashed'"),'transparency':lit('0D'),'dataLabelShow':lit('true'),'displayName':lit("'"+name+"'"),'dataLabelText':lit("'ValueAndName'")}}]

# Retain the existing page objects and visuals; move the trend into its named page.
for path in overview.glob('visuals/*/visual.json'):
    d=load(path);v=d['visual'];t=v['visualType']
    if t=='lineChart':
        d['position'].update(x=28,y=190,width=1384,height=300)
        v.setdefault('objects',{})['y1AxisReferenceLine']=reference('24-month mean',float(monthly.mean()))
        v['visualContainerObjects']['title']=props(show='true',text="'January 2025 peaks at 3,455 | Review the concentrated increase'",fontSize='14D')
        tooltips(d);save(d,trends);path.unlink();continue
    if d['name']=='jan2025spikecallout':
        d['position'].update(x=28,y=92,width=1384,height=90)
        paragraphs=v['objects']['general'][0]['properties']['paragraphs']
        paragraphs[0]['textRuns'][0]['value']='Dec 2024: 632 → Jan 2025: 3,455 (+446.68%). Block, Inc. | Unauthorized transactions or other transaction problem: +638; Fraud or scam: +423.'
        paragraphs[1]['textRuns'][0]['value']='These pairs explain 37.58% of the net increase. Fixed-period decomposition; descriptive reference mean does not establish seasonality.'
        save(d,trends);path.unlink();continue
    if t=='clusteredBarChart':
        d['position'].update(y=330,height=560)
        kind='Company' if 'filterConfig' in d else 'Issue'
        v.setdefault('objects',{})['dataPoint']=[{'properties':{'fill':{'solid':{'color':{'expr':fld(kind+' Bar Color')}}}}}]
        v['visualContainerObjects']['title']=[{'properties':{'show':lit('true'),'text':{'expr':fld(kind+' Driver Title')},'fontSize':lit('14D')}}]
        tooltips(d)
    save(d,overview)

# Context notes are filter-aware DAX text measures displayed as compact cards.
for i,(measure,x) in enumerate([('Annual Comparison Note',28),('Illustrative SLA Note',320),('Late Concentration Note',612)]):
    d={'$schema':schema,'name':'contextnote'+str(i),'position':dict(x=x,y=230,z=9500,width=285,height=70),'visual':{'visualType':'card','query':{'queryState':{'Values':{'projections':[proj(measure)]}}},'objects':{'labels':props(fontSize='11D'),'categoryLabels':props(show='false')},'drillFilterOtherVisuals':True}}
    save(d,overview)
textbox(overview,'benchmarkdisclosure','98% is illustrative; no internal SLA agreed.',320,300,500,28,10)
textbox(overview,'companyexposure','Raw complaint counts only — not normalized by active user base or transaction volume.',848,895,564,45,10)

trendpage=load(overview/'page.json');trendpage.update(name='trendsdecision',displayName='Trends')
(trends/'page.json').write_text(json.dumps(trendpage,indent=2))
textbox(trends,'trendheading','Digital wallet | Investigate the January increase',28,12,1384,65,24)
textbox(trends,'trendfooter','Full-period baseline: mean 960.96 complaints/month. Reference lines are descriptive, not a seasonality or causal model.',28,927,1384,55,11)
water={'$schema':schema,'name':'spikewaterfall','position':dict(x=28,y=520,z=0,width=1384,height=385),'visual':{'visualType':'waterfallChart','query':{'queryState':{'Category':{'projections':[proj('Driver',False,'SpikeDrivers')]},'Y':{'projections':[proj('Net Complaint Change',True,'SpikeDrivers')]},'Tooltips':{'projections':[proj('Company',False,'SpikeDrivers'),proj('Issue',False,'SpikeDrivers'),proj('December Complaints',True,'SpikeDrivers'),proj('January Complaints',True,'SpikeDrivers')]}},'sortDefinition':{'sort':[{'field':fld('SortOrder',False,'SpikeDrivers'),'direction':'Ascending'}]}},'visualContainerObjects':{'title':props(show='true',text="'Company–issue contributions | Net increase = 2,823'",fontSize='14D')},'drillFilterOtherVisuals':True}}
save(water,trends)

page=load(responses/'page.json');page['displayName']='Responses';(responses/'page.json').write_text(json.dumps(page,indent=2))
for path in responses.glob('visuals/*/visual.json'):
    d=load(path);v=d['visual']
    if v['visualType']=='scatterChart':
        d['position'].update(x=28,y=245,width=1384,height=400)
        v.setdefault('objects',{})['xAxisReferenceLine']=reference('Mean issue volume | full period',float(xmean))
        v['objects']['y1AxisReferenceLine']=reference('Mean issue late rate | full period',float(ymean))
        v['objects']['dataPoint']=[{'properties':{'fill':{'solid':{'color':{'expr':fld('Priority Color')}}}}}]
        v['visualContainerObjects']['title']=props(show='true',text="'Priority #1: high volume + high late rate | Hover points to inspect'",fontSize='14D')
        tooltips(d)
    if v['visualType']=='tableEx':
        # The table is retained as optional hidden supporting detail, outside the core visual layout.
        d['isHidden']=True
    if v['visualType']=='hundredPercentStackedBarChart':
        d['position'].update(y=680,height=230)
        v['visualContainerObjects']['title']=props(show='true',text="'Recorded outcomes by issue | Explanation does not establish resolution'",fontSize='14D')
        tooltips(d)
    save(d,responses)
textbox(responses,'quadrantrule','Priority #1 = above both full-period issue means: 2,562.56 complaints and 2.75% late. Fund-access complaints: 4,404 and 3.43%. Baselines stay fixed under Year filtering.',28,645,1384,35,11)

# Denominators remain explicit on the supporting comparison page.
comp=pages/'companycomparison'
textbox(comp,'denominatornote','2024–2025 baseline | Block overall share: 8,723 / 23,063 = 37.82%. Block + leading issue / full extract: 3,291 / 23,063 = 14.27%.',28,860,1384,60,11)
p=pages/'pages.json';d=load(p);d['pageOrder']=['78a653e2244d8e78e5ed','trendsdecision','2ce4cee11949bb060a4c','companycomparison'];d['activePageName']='78a653e2244d8e78e5ed';p.write_text(json.dumps(d,indent=2))
print('Decision report definitions prepared. Notebook Q5–Q10 preserved.')
