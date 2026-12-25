"""Build an independent, single-page Power BI executive complaint dashboard."""
from pathlib import Path
import copy, json, re, shutil, textwrap, hashlib
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'
SRC=OUT/'wallet_operations_final.Report'
REPORT=OUT/'wallet_executive_overview.Report'
MODEL=OUT/'wallet_executive_overview.SemanticModel'
if not REPORT.exists():shutil.copytree(SRC,REPORT,ignore=shutil.ignore_patterns('pages','.pbi'))
if not MODEL.exists():shutil.copytree(OUT/'wallet_operations_final.SemanticModel',MODEL)
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
write(OUT/'wallet_executive_overview.pbip',{'version':'1.0','artifacts':[{'report':{'path':REPORT.name}}],'settings':{'enableAutoRecovery':True}})
d=load(REPORT/'definition.pbir');d['datasetReference']['byPath']['path']='../'+MODEL.name;write(REPORT/'definition.pbir',d)
PAGE='executiveoverview'
P=REPORT/'definition/pages'/PAGE
write(REPORT/'definition/pages/pages.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json','pageOrder':[PAGE],'activePageName':PAGE})
def lit(x):return {'expr':{'Literal':{'Value':str(x)}}}
def tx(x):return lit("'"+x.replace("'","''")+"'")
def co(x):return {'solid':{'color':tx(x)}}
def pr(**kw):return [{'properties':kw}]
BG='#244E70';NAVY='#0B3260';WHITE='#F8F9FA';GOLD='#E6D294';CORAL='#CE431C';MUTED='#576779';BLUE='#276C9D'
write(P/'page.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.2.0/schema.json','name':PAGE,'displayName':'Executive Overview','displayOption':'FitToPage','height':1080,'width':1920,'objects':{'background':pr(color=co(BG),transparency=lit('0D'))}})
def measure(n,entity='Complaints'):return {'Measure':{'Expression':{'SourceRef':{'Entity':entity}},'Property':n}}
def column(n,entity='Complaints'):return {'Column':{'Expression':{'SourceRef':{'Entity':entity}},'Property':n}}
def projection(n,entity='Complaints',col=False):return {'field':column(n,entity) if col else measure(n,entity),'queryRef':entity+'.'+n,'nativeQueryRef':n}
def save(d):write(P/'visuals'/d['name']/'visual.json',d)
def shell(name,typ,x,y,w,h,z=100):return {'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.16.0/schema.json','name':name,'position':{'x':x,'y':y,'width':w,'height':h,'z':z},'visual':{'visualType':typ,'drillFilterOtherVisuals':True}}
def frame(d,bg=WHITE,border=True):
 d['visual']['visualContainerObjects']={'background':pr(show=lit('true'),color=co(bg),transparency=lit('0D')),'border':pr(show=lit('true' if border else 'false'),color=co('#CDD4DC'),radius=lit('9D')),'dropShadow':pr(show=lit('false')),'subTitle':pr(show=lit('false'))}
def title(d,s=None,expression=None):
 d['visual'].setdefault('visualContainerObjects',{})['title']=pr(show=lit('true'),text={'expr':expression} if expression else tx(s),fontSize=lit('18D'),fontColor=co(NAVY),fontFamily=tx('Segoe UI Semibold'))
def text(name,x,y,w,h,lines,bg=None,size=14,color=NAVY):
 d=shell(name,'textbox',x,y,w,h,9000);frame(d,bg or BG,bg is not None)
 if bg is None:d['visual']['visualContainerObjects']['background']=pr(show=lit('false'))
 pars=[]
 for value in lines:
  value,fs,tint,bold=value if isinstance(value,tuple) else (value,size,color,False)
  pars.append({'textRuns':[{'value':value,'textStyle':{'fontSize':str(fs)+'pt','fontFamily':'Segoe UI Semibold' if bold else 'Arial','color':tint}}]})
 d['visual']['objects']={'general':pr(paragraphs=pars)};save(d);return d
def card(name,m,label,x,y,w,h,bg=WHITE,size=38,color=NAVY,context=False):
 d=shell(name,'card',x,y,w,h,1000);frame(d,bg,False)
 d['visual']['query']={'queryState':{'Values':{'projections':[projection(m)]}}}
 d['visual']['objects']={'labels':pr(fontSize=lit(str(size)+'D'),fontFamily=tx('Arial'),color=co(color),labelDisplayUnits=lit('1D')),'categoryLabels':pr(show=lit('false'))}
 if context:d['visual']['visualContainerObjects']['title']=pr(show=lit('false'))
 else:title(d,label)
 save(d);return d
def source(page,name):return copy.deepcopy(load(SRC/'definition/pages'/page/'visuals'/name/'visual.json'))
def place(d,name,x,y,w,h):
 d['name']=name;d['position']={'x':x,'y':y,'width':w,'height':h,'z':100};d.pop('isHidden',None);frame(d)
 o=d['visual'].setdefault('objects',{})
 for axis in ['categoryAxis','valueAxis']:
  a=o.setdefault(axis,[{'properties':{}}])[0]['properties'];a.update(fontSize=lit('14D'),labelColor=co(MUTED),showAxisTitle=lit('false'))
 o.setdefault('labels',[{'properties':{}}])[0]['properties'].update(fontSize=lit('13D'),labelDisplayUnits=lit('1D'))
 o.setdefault('legend',[{'properties':{}}])[0]['properties'].update(show=lit('false'))
 return d
def tooltips(d):d['visual']['query']['queryState']['Tooltips']={'projections':[projection(n) for n in ['Total Complaints','Late Complaints','Late Response Rate','Point Share of Complaints']]}

# The independent model keeps the original Issue column. This display column adds line breaks only.
df=pd.read_csv(ROOT/'data/raw/digital_wallet_2024_2025.csv',dtype=str)
labels={s:'\n'.join(textwrap.wrap(s,width=31,break_long_words=False,break_on_hyphens=False)) for s in df.Issue.unique()}
cp=MODEL/'definition/tables/Complaints.tmdl'
s=cp.read_text(encoding='utf-8')
if "column 'Issue Wrapped'" not in s:
 parts=['SWITCH(Complaints[Issue],']
 for raw,wrapped in labels.items():
  expr=' & UNICHAR(10) & '.join('"'+line.replace('"','""')+'"' for line in wrapped.splitlines())
  parts.append('    "'+raw.replace('"','""')+'", '+expr+',')
 parts.extend(['    Complaints[Issue]',' )'])
 wrapped='\n'.join('\t\t\t'+line for line in parts)
 s=s.replace("\n\tcolumn 'Date received'", "\n\tcolumn 'Issue Wrapped' =\n"+wrapped+"\n\t\tdataType: string\n\t\tsummarizeBy: none\n\n\tcolumn 'Date received'",1)
 # These denominators must clear the new display category as well as the original issue.
 for n in ['Point Share of Complaints','Issue Share of Complaints','Leading Issue Share']:
  start=s.index("\tmeasure '"+n+"'")
  end=s.find('\n\tmeasure ',start+1)
  if end<0:end=s.find('\n\tcolumn ',start+1)
  part=s[start:end].replace('REMOVEFILTERS(Complaints[Issue])','REMOVEFILTERS(Complaints[Issue]), REMOVEFILTERS(Complaints[Issue Wrapped])')
  s=s[:start]+part+s[end:]

new={
 'Companies Reported':('DISTINCTCOUNT(Complaints[Company])','#,0'),
 'Top Issue Share':('''VAR I = TOPN(1, VALUES(Complaints[Issue]), [Total Complaints], DESC, Complaints[Issue], ASC)
RETURN DIVIDE(SUMX(I,[Total Complaints]),[Total Complaints])''','0.00%'),
 'Annual Change %':('''VAR A = CALCULATE([Total Complaints], REMOVEFILTERS(DateTable), DateTable[Year] = 2024)
VAR B = CALCULATE([Total Complaints], REMOVEFILTERS(DateTable), DateTable[Year] = 2025)
RETURN DIVIDE(B-A,A)''','+0.00%;-0.00%;0.00%'),
 'Late Rate Note':('FORMAT([Late Response Rate],"0.00%") & " of known response statuses"',None),
 'Executive Issue Share':('DIVIDE([Total Complaints], CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Issue Wrapped])))','0.00%'),
 'Executive Company Title':('''VAR T = TOPN(5, ALLSELECTED(Complaints[Company]), [Total Complaints], DESC, Complaints[Company], ASC)
RETURN "Top 5 companies | " & FORMAT(DIVIDE(SUMX(T,[Total Complaints]),CALCULATE([Total Complaints],REMOVEFILTERS(Complaints[Company]))),"0.00%") & " of complaints"''',None),
 'Executive Company Color':('''VAR T = TOPN(1, ALLSELECTED(Complaints[Company]), [Total Complaints], DESC, Complaints[Company], ASC)
RETURN IF(SELECTEDVALUE(Complaints[Company]) IN T,"#CE431C","#0B3260")''',None),
 'Executive Issue Title':('''VAR T = TOPN(5, ALLSELECTED(Complaints[Issue]), [Total Complaints], DESC, Complaints[Issue], ASC)
RETURN "Top 5 issues | " & FORMAT(DIVIDE(SUMX(T,[Total Complaints]),CALCULATE([Total Complaints],REMOVEFILTERS(Complaints[Issue Wrapped]))),"0.00%") & " of selection"''',None),
 'Executive Issue Color':('''VAR T = TOPN(1, ALLSELECTED(Complaints[Issue Wrapped]), [Total Complaints], DESC, Complaints[Issue Wrapped], ASC)
RETURN IF(SELECTEDVALUE(Complaints[Issue Wrapped]) IN T,"#CE431C","#0B3260")''',None),
 'Executive Trend Title':('''VAR T = TOPN(1, ADDCOLUMNS(VALUES(DateTable[YearMonth]),"N",[Total Complaints]),[N],DESC,DateTable[YearMonth],ASC)
RETURN "Monthly complaints | Peak " & CONCATENATEX(T,DateTable[YearMonth] & ": " & FORMAT([N],"#,0"),"")''',None),
 'Executive Action Note':('''VAR T = TOPN(2, ALLSELECTED(Complaints[Issue]), [Late Complaints], DESC, Complaints[Issue], ASC)
RETURN "Late-response workload: " & CONCATENATEX(T,Complaints[Issue] & " (" & FORMAT([Late Complaints],"#,0") & ")","; ",[Late Complaints],DESC)''',None),
 'Gauge Minimum':('0','0%'),'Gauge Maximum':('1','0%'),'Illustrative Timely Target':('0.98','0%')}
for n,(expr,fmt) in new.items():
 if "\tmeasure '"+n+"'" in s:continue
 block="\n\tmeasure '"+n+"' =\n"+'\n'.join('\t\t\t'+line for line in expr.splitlines())+'\n'
 if fmt:block+='\t\tformatString: '+fmt+'\n'
 s=s.replace("\n\tcolumn 'Date received'",block+"\n\tcolumn 'Date received'",1)
cp.write_text(s,encoding='utf-8')

# Header and left filter rail.
text('dashboardheading',254,18,1646,76,[('Digital Wallet Complaint Operations | 2024-2025',30,NAVY,True)],bg=WHITE)
text('raillogo',20,25,214,86,[('WALLET',24,'#FFFFFF',True),('OPERATIONS',17,GOLD,True)])
text('railsegment',20,139,214,100,[('CUSTOMER OPERATIONS',12,GOLD,True),('Mobile or digital wallet',15,'#FFFFFF',False)])
for idx,(col,entity,label,y) in enumerate([('Year','DateTable','Received year',300),('Company','Complaints','Company',468),('Issue','Complaints','Issue',636)]):
 text('filterlabel'+str(idx),20,y-43,214,48,[(label,16,'#FFFFFF',True)])
 d=source('78a653e2244d8e78e5ed','3b8ddc76f4b84140872a');d['name']='filter'+str(idx);d['position']={'x':20,'y':y,'width':214,'height':118,'z':100};d.pop('filterConfig',None);frame(d)
 d['visual']['query']['queryState']['Values']['projections']=[dict(projection(col,entity,True),active=True)]
 d['visual']['visualContainerObjects']['title']=pr(show=lit('false'))
 d['visual'].setdefault('objects',{})['header']=pr(show=lit('true'),text=tx(label),fontColor=co(NAVY),textSize=lit('13D'))
 save(d)
text('railnotes',20,820,214,245,[('DATA NOTES',13,GOLD,True),('Snapshot: Dec 7, 2026',11,'#FFFFFF',False),('Raw counts, not customer-normalized rates.',11,'#FFFFFF',False),('Timely response does not establish resolution.',11,'#FFFFFF',False),('Annual change always compares 2025 with 2024.',11,'#FFFFFF',False)])

# Five non-duplicated KPI groups. Context is a separate card or text strip below each main value.
kpis=[('total','Total Complaints','Published complaints',GOLD,30),('growth','Annual Change %','2025 vs 2024 change',WHITE,32),('late','Late Complaints','Late responses',WHITE,32),('leading','Top Issue Share','Leading issue share',WHITE,32),('companies','Companies Reported','Companies reported',WHITE,32)]
for i,(name,m,label,bg,sz) in enumerate(kpis):
 x=254+i*332;card('kpi'+name,m,label,x,112,316,114,bg,sz,CORAL if name=='late' else NAVY)
 if name=='late':card('latecontext','Late Rate Note','',x,218,316,66,bg,12,context=True)
 else:
  note={'total':'Published CFPB wallet records','growth':'Fixed calendar-year comparison','leading':'Highest-volume issue in current selection','companies':'Distinct companies in current selection'}[name]
  text('note'+name,x,226,316,58,[note],bg=bg,size=11,color=MUTED)

# Company ranking, trend and top-issue distribution retain full source labels in tooltips.
d=place(source('78a653e2244d8e78e5ed','2777307258c73ec17bba'),'topcompanies',254,302,528,678)
title(d,expression=measure('Executive Company Title'))
d['visual']['objects']['dataPoint']=[{'selector':{'data':[{'dataViewWildcard':{'matchingOption':1}}]},'properties':{'fill':{'solid':{'color':{'expr':measure('Executive Company Color')}}}}}]
tooltips(d);save(d)
d=place(source('trendsdecision','f779dcffd8dc99039e71'),'monthlytrend',798,302,720,322)
title(d,expression=measure('Executive Trend Title'));tooltips(d);save(d)
d=place(source('78a653e2244d8e78e5ed','310fd87976282481a699'),'topissues',798,640,720,340)
d['visual']['query']['queryState']['Category']['projections']=[dict(projection('Issue Wrapped',col=True),active=True)]
d['visual']['objects']['categoryAxis'][0]['properties'].update(fontSize=lit('12D'),maxMarginFactor=lit('0.58D'))
d['visual']['objects']['dataPoint']=[{'selector':{'data':[{'dataViewWildcard':{'matchingOption':1}}]},'properties':{'fill':{'solid':{'color':{'expr':measure('Executive Issue Color')}}}}}]
# Reuse the proven Top N filter structure and substitute the display category.
d['filterConfig']=copy.deepcopy(load(SRC/'definition/pages/78a653e2244d8e78e5ed/visuals/2777307258c73ec17bba/visual.json')['filterConfig'])
def replace_columns(value):
 if isinstance(value,dict):
  for k,v in list(value.items()):
   if k=='Property' and v=='Company':value[k]='Issue Wrapped'
   else:replace_columns(v)
 elif isinstance(value,list):
  for v in value:replace_columns(v)
replace_columns(d['filterConfig'])
title(d,expression=measure('Executive Issue Title'));tooltips(d);save(d)

# Timeliness is not resolution. The target is explicitly illustrative.
g=shell('timelinessgauge','gauge',1534,302,366,322);frame(g);title(g,'Timely response rate')
g['visual']['query']={'queryState':{role:{'projections':[projection(n)]} for role,n in [('Y','Timely Response %'),('MinValue','Gauge Minimum'),('MaxValue','Gauge Maximum'),('TargetValue','Illustrative Timely Target')]}}
g['visual']['objects']={'dataPoint':pr(fill=co(NAVY),target=co(CORAL)),'labels':pr(fontSize=lit('12D'),color=co(MUTED)),'calloutValue':pr(fontSize=lit('32D'),color=co(NAVY))}
save(g)
text('gaugecontext',1544,570,346,52,['98% target is illustrative, not an agreed SLA.'],size=11,color=MUTED)

# Four actual response categories, rather than an invented resolved/unresolved split.
panel=text('responsepanel',1534,640,366,340,[('Recorded response outcomes',17,NAVY,True)],bg=WHITE)
panel['position']['z']=0;save(panel)
d=shell('outcomedonut','donutChart',1558,685,318,180);frame(d,WHITE,False)
d['visual']['visualContainerObjects']['title']=pr(show=lit('false'))
d['visual']['query']={'queryState':{'Category':{'projections':[dict(projection('Company response to consumer',col=True),active=True)]},'Y':{'projections':[projection('Total Complaints')]}}}
d['visual']['objects']={'legend':pr(show=lit('false')),'labels':pr(show=lit('true'),labelStyle=tx('Percent of total'),fontSize=lit('11D'))}
save(d)

# The issue table wraps long labels and adds rates directly beside complaint volume.
# This keeps the original issue wording fully readable on a single-page dashboard.
d=load(P/'visuals/topissues/visual.json')
d['visual']['visualType']='tableEx'
d['position']['height']=354
d['visual']['query']['queryState']={'Values':{'projections':[projection('Issue Wrapped',col=True),projection('Total Complaints'),projection('Executive Issue Share'),projection('Late Response Rate')]}}
d['visual']['objects']={
 'general':pr(autoSizeColumnWidth=lit('false')),
 'values':pr(fontSize=lit('12D'),fontFamily=tx('Arial'),fontColorPrimary=co(NAVY),wordWrap=lit('true')),
 'columnHeaders':pr(fontSize=lit('12D'),fontFamily=tx('Arial'),fontColor=co(NAVY),wordWrap=lit('true'),autoSizeColumnWidth=lit('false'),columnAdjustment=tx('fixedWidth')),
 'grid':pr(rowPadding=lit('3D'),gridVertical=lit('false'),gridHorizontal=lit('true')),
 'total':pr(totals=lit('false')),
 'columnWidth':[
  {'selector':{'metadata':ref},'properties':{'value':lit(str(w)+'D')}}
  for ref,w in [('Complaints.Issue Wrapped',360),('Complaints.Total Complaints',98),('Complaints.Executive Issue Share',100),('Complaints.Late Response Rate',100)]]}
# Short headers describe the measures, while model names remain unchanged.
for proj,label in zip(d['visual']['query']['queryState']['Values']['projections'],['Issue','Complaints','Selection share','Late rate']):
 proj['nativeQueryRef']=label
 proj['displayName']=label
save(d)

# Preserve and place the actual native Clear All Slicers button created in Desktop.
for p in (P/'visuals').glob('*/visual.json'):
 d=load(p)
 if d['visual']['visualType']=='actionButton':
  d['position'].update(x=20,y=754,width=214,height=52,z=10000)
  for item in d['visual'].get('objects',{}).get('text',[]):
   if item.get('selector',{}).get('id')=='default':
    item['properties'].update(text=tx('Clear all filters'),fontSize=lit('14D'),fontColor=co('#FFFFFF'))
  save(d)
legend=[('Closed with explanation',NAVY),('Closed with monetary relief',BLUE),('Closed with non-monetary relief','#D6B867'),('Untimely response',CORAL)]
for i,(label,tint) in enumerate(legend):text('outcomekey'+str(i),1548,850+i*29,338,42,[(label,11,tint,False)])

card('workloadnote','Executive Action Note','',254,994,1646,74,WHITE,13,context=True)

# Set category colors explicitly so the custom key matches the donut's real categories.
d=load(P/'visuals/outcomedonut/visual.json')
d['visual']['objects']['dataPoint']=[]
for label,tint in legend:
 selector={'data':[{'scopeId':{'Comparison':{'ComparisonKind':0,'Left':column('Company response to consumer'),'Right':{'Literal':{'Value':"'"+label+"'"}}}}}]}
 d['visual']['objects']['dataPoint'].append({'selector':selector,'properties':{'fill':co(tint)}})
save(d)

expected={'total':len(df),'unique_ids':df['Complaint ID'].nunique(),'companies':df.Company.nunique(),'issues':df.Issue.nunique(),'timely':int(df['Timely response?'].eq('Yes').sum()),'late':int(df['Timely response?'].eq('No').sum()),'timely_pct':100*df['Timely response?'].eq('Yes').mean(),'leading_issue_share_pct':100*df.Issue.value_counts().iloc[0]/len(df),'top5_company_share_pct':100*df.Company.value_counts().head(5).sum()/len(df),'top5_issue_share_pct':100*df.Issue.value_counts().head(5).sum()/len(df),'response_outcomes':df['Company response to consumer'].value_counts().to_dict(),'display_labels':labels,'source_csv_sha256':hashlib.sha256((ROOT/'data/raw/digital_wallet_2024_2025.csv').read_bytes()).hexdigest()}
write(OUT/'executive_overview_validation.json',expected)
assert expected['total']==expected['unique_ids']==23063
assert expected['companies']==264
assert all(raw==wrapped.replace('\n',' ') for raw,wrapped in labels.items())
print(json.dumps(expected,indent=2))
print('Independent executive project:',OUT/'wallet_executive_overview.pbip')
