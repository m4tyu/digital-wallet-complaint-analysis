"""Apply the approved customer-service dashboard reference to three PBIR pages."""
from pathlib import Path
import copy
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
REPORT = OUT / 'wallet_operations_final.Report'
MODEL = OUT / 'wallet_operations_final.SemanticModel'
PAGES = REPORT / 'definition/pages'
BACKUP = OUT / 'before_reference_redesign'
if not BACKUP.exists():
    BACKUP.mkdir()
    shutil.copytree(REPORT, BACKUP / REPORT.name, ignore=shutil.ignore_patterns('.pbi'))
    shutil.copytree(MODEL, BACKUP / MODEL.name, ignore=shutil.ignore_patterns('.pbi'))
    shutil.copy2(OUT / 'wallet_operations_final.pbip', BACKUP)

BG = '#F1F3F4'
WHITE = '#FFFFFF'
INK = '#273238'
MUTED = '#6B757C'
TEAL = '#147D92'
CORAL = '#C76652'
EDGE = '#E1E5E7'

def lit(x): return {'expr': {'Literal': {'Value': str(x)}}}
def txt(x): return lit("'" + x.replace("'", "''") + "'")
def color(x): return {'solid': {'color': txt(x)}}
def props(**kw): return [{'properties': kw}]
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8')
def visual_path(page, name): return PAGES / page / 'visuals' / name / 'visual.json'
def save(page, d): write(visual_path(page, d['name']), d)
def pos(d, x, y, w, h, z=None):
    d['position'].update(x=x, y=y, width=w, height=h)
    if z is not None: d['position']['z'] = z
def container(d, panel=True, edge=True):
    c = d['visual'].setdefault('visualContainerObjects', {})
    c['background'] = props(show=lit('true'), color=color(WHITE), transparency=lit('0D' if panel else '100D'))
    c['border'] = props(show=lit('true' if edge else 'false'), color=color(EDGE), radius=lit('4D'))
    c['dropShadow'] = props(show=lit('false'))
    c['subTitle'] = props(show=lit('false'))
    if 'title' in c:
        for item in c['title']:
            item['properties'].update(fontColor=color(INK), fontFamily=txt('Segoe UI Semibold'), fontSize=lit('14D'))
    return c
def title(d, label):
    d['visual'].setdefault('visualContainerObjects', {})['title'] = props(show=lit('true'), text=txt(label), fontSize=lit('14D'), fontColor=color(INK))
def text_box(page, name, x, y, w, h, lines, panel=False, size=11, ink=INK, z=9000):
    paragraphs=[]
    for line in lines:
        value, font, weight, tint = line if isinstance(line, tuple) else (line, size, False, ink)
        paragraphs.append({'textRuns':[{'value':value, 'textStyle':{'fontSize':f'{font}pt', 'fontFamily':'Segoe UI Semibold' if weight else 'Segoe UI', 'color':tint}}]})
    d={'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.16.0/schema.json',
       'name':name,'position':{'x':x,'y':y,'width':w,'height':h,'z':z},
       'visual':{'visualType':'textbox','objects':{'general':props(paragraphs=paragraphs)},'drillFilterOtherVisuals':True}}
    container(d,panel=panel,edge=panel)
    save(page,d)
    return d
def panel(page,name,x,y,w,h):
    d=text_box(page,name,x,y,w,h,[''],True,z=0)
    d['isHidden']=True
    save(page,d)
    return d
def field(entity, name): return {'Measure':{'Expression':{'SourceRef':{'Entity':entity}},'Property':name}}
def card(page,name,entity,measure,label,x,y,w,h,tint=INK,context=False):
    x-=12
    w+=24
    y,h=(224,72) if context else (104,124)
    d={'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.16.0/schema.json',
       'name':name,'position':{'x':x,'y':y,'width':w,'height':h,'z':1000},
       'visual':{'visualType':'card','query':{'queryState':{'Values':{'projections':[{'field':field(entity,measure),'queryRef':f'{entity}.{measure}','nativeQueryRef':measure}]}}},
       'objects':{'labels':props(fontSize=lit('12D' if context else '26D'),fontFamily=txt('Arial'), color=color(tint),labelDisplayUnits=lit('1D')),
                  'categoryLabels':props(show=lit('false'))},'drillFilterOtherVisuals':True}}
    container(d,True,False)
    title(d,label)
    if context: d['visual']['visualContainerObjects']['title']=props(show=lit('false'))
    save(page,d)
    return d

overview='78a653e2244d8e78e5ed'
trends='trendsdecision'
responses='2ce4cee11949bb060a4c'
titles={overview:('Digital Wallet Operations','01 / OVERVIEW'),trends:('Complaint Trends & Spike Review','02 / TRENDS'),responses:('Response Performance & Priorities','03 / RESPONSES')}
for page in [overview,trends,responses]:
    pp=PAGES/page/'page.json';d=load(pp)
    d.update(height=1000,width=1440,displayOption='FitToPage')
    d.setdefault('objects',{})['background']=props(color=color(BG),transparency=lit('0D'))
    write(pp,d)
    for p in (PAGES/page/'visuals').glob('*/visual.json'):
        v=load(p);typ=v['visual']['visualType']
        if typ=='textbox':
            # Existing text is replaced by the reference layout without removing audit history.
            v['isHidden']=True
        elif typ!='tableEx':
            v.pop('isHidden',None)
            container(v,True,typ not in ('card','slicer'))
            obj=v['visual'].setdefault('objects',{})
            if typ not in ('card','slicer'):
                for axis in ['categoryAxis','valueAxis']:
                    ent=obj.setdefault(axis,[{'properties':{}}])[0]['properties']
                    ent.update(fontSize=lit('13D'),labelColor=color(MUTED),showAxisTitle=lit('false'))
                obj.setdefault('legend',[{'properties':{}}])[0]['properties'].update(fontSize=lit('10D'),labelColor=color(MUTED),showTitle=lit('false'))
        save(page,v)
    panel(page,'refheaderpanel',24,16,1392,70)
    text_box(page,'refheading',24,16,1392,70,[(titles[page][0],22,True,INK)],panel=True)
    text_box(page,'refpageindex',1090,27,310,54,[(titles[page][1],12,True,TEAL)])
    panel(page,'refdatepanel',24,104,208,142)
    for i,(x,w) in enumerate([(248,378),(642,378),(1036,380)]): panel(page,f'refkpi{i}',x,104,w,142)
    text_box(page,'refsourcefooter',24,944,1392,48,['CFPB complaints | 2024-2025 | Snapshot: Dec 7, 2026 | Allegations, not verified misconduct. Timeliness does not establish resolution.'],size=10,ink=MUTED)

# Model expressions retain the existing schema and definitions. New card derives from existing spike totals.
spike=MODEL/'definition/tables/SpikeDrivers.tmdl'
s=spike.read_text(encoding='utf-8')
if "measure 'Spike MoM Change %'" not in s:
    s=s.replace('\n\tcolumn SortOrder',"\n\tmeasure 'Spike MoM Change %' = DIVIDE([January Complaints] - [December Complaints], [December Complaints])\n\t\tformatString: +0.00%;-0.00%;0.00%\n\n\tcolumn SortOrder")
for name in ['December Complaints','January Complaints']:
    s=re.sub(r"(\tmeasure '"+name+r"' =[^\n]+\n)(?!\t\tformatString:)",r'\1\t\tformatString: #,0\n',s)
spike.write_text(s,encoding='utf-8')
cp=MODEL/'definition/tables/Complaints.tmdl'
s=cp.read_text(encoding='utf-8')
for name in ['Total Complaints','Unique Complaint IDs','Late Complaints','Timely Complaints']:
    pat=r"(\tmeasure '"+re.escape(name)+r"' =.*?\n\t\tformatString:) 0(?=\r?\n)"
    s=re.sub(pat,r'\1 #,0',s,flags=re.S)
cp.write_text(s,encoding='utf-8')

for page in [overview,responses]:
    for p in (PAGES/page/'visuals').glob('*/visual.json'):
        d=load(p);v=d['visual'];typ=v['visualType']
        if typ=='slicer':
            pos(d,24,104,208,180,1000);container(d,True,False);save(page,d)
        elif typ=='card': d['isHidden']=True;save(page,d)
    for name in ['refdateheading','refdatehint']:
        p=visual_path(page,name)
        if p.exists():
            d=load(p);d['isHidden']=True;save(page,d)
    card(page,'reftotal','Complaints','Total Complaints','Published complaints',260,114,354,88)
    card(page,'reftimely','Complaints','Timely Response %','Timely response',654,114,354,88,TEAL)
    card(page,'reflate','Complaints','Late Complaints','Late responses',1048,114,356,88,CORAL)
    card(page,'refcontexttotal','Complaints','Annual Comparison Note','',260,204,354,30,context=True)
    card(page,'refcontexttimely','Complaints','Illustrative SLA Note','',654,204,354,30,context=True)
    card(page,'refcontextlate','Complaints','Late Concentration Note','',1048,204,356,30,context=True)

# OVERVIEW: full labels get the wider column; Top 5 companies use the narrower column.
for name,box in [('310fd87976282481a699',(24,308,860,586)),('2777307258c73ec17bba',(900,308,516,586))]:
    d=load(visual_path(overview,name));pos(d,*box);save(overview,d)
text_box(overview,'refexposure',24,896,1392,48,['Raw complaint counts only - not normalized by active user base or transaction volume. 98% timely target is illustrative.'],size=10,ink=MUTED)

# TRENDS: the reference layout is adapted to a fixed-period spike investigation.
text_box(trends,'reffixedperiod',24,104,208,180,[('REVIEW PERIOD',11,True,MUTED)],panel=True)
text_box(trends,'refperiodvalue',36,153,184,58,[('2024 - 2025',18,True,INK)])
text_box(trends,'refperiodnote',36,218,184,54,['Fixed full-period view'],size=10,ink=MUTED)
card(trends,'refjan','SpikeDrivers','January Complaints','January 2025 complaints',260,114,354,88,TEAL)
card(trends,'refmom','SpikeDrivers','Spike MoM Change %','Change vs December 2024',654,114,354,88,CORAL)
card(trends,'refnet','SpikeDrivers','Net Complaint Change','Net complaint increase',1048,114,356,88)
text_box(trends,'refjancontext',248,232,378,52,['December 2024: 632 complaints'],panel=True,size=10,ink=MUTED)
text_box(trends,'refmomcontext',642,232,378,52,['Same extract, adjacent calendar months'],panel=True,size=10,ink=MUTED)
text_box(trends,'refnetcontext',1036,232,380,52,['3,455 minus 632 complaints'],panel=True,size=10,ink=MUTED)
d=load(visual_path(trends,'f779dcffd8dc99039e71'));pos(d,24,308,860,302)
title(d,'Monthly complaints | January 2025 peaks at 3,455')
save(trends,d)
text_box(trends,'refspikecallout',900,308,516,302,[('SPIKE CONTRIBUTORS',11,True,MUTED)],panel=True)
text_box(trends,'refspikeheadline',912,347,492,60,[('Block, Inc. | +1,061 net complaints',17,True,TEAL)])
text_box(trends,'refspikeshare',912,398,492,66,['Two company-issue pairs explain 37.58% of the net increase.'],size=12)
text_box(trends,'refspikedriver1',912,458,492,66,['+638 | Unauthorized transactions or other transaction problem'],size=11)
text_box(trends,'refspikedriver2',912,512,492,45,['+423 | Fraud or scam'],size=11)
text_box(trends,'refspikecaveat',912,554,492,54,['Investigation cohorts, not verified causes.'],size=10,ink=MUTED)
d=load(visual_path(trends,'spikewaterfall'));pos(d,24,626,1392,297)
title(d,'Company-issue contributions | Net increase = 2,823')
d['visual'].setdefault('objects',{})['labels']=props(show=lit('true'),labelDisplayUnits=lit('1D'),labelPrecision=lit('0L'),fontSize=lit('11D'))
save(trends,d)
text_box(trends,'refmeanfooter',24,916,1392,44,['Reference mean: 960.96 complaints/month over 24 months. Descriptive baseline; no seasonal or causal model.'],size=10,ink=MUTED)

# RESPONSES: nine outcome rows have enough height, with a separate priority panel.
d=load(visual_path(responses,'volumevslateresponse'));pos(d,24,308,770,586)
title(d,'Priority matrix | Volume vs late response rate')
o=d['visual'].setdefault('objects',{})
o['categoryAxis'][0]['properties']['showAxisTitle']=lit('true')
o['valueAxis'][0]['properties']['showAxisTitle']=lit('true')
for key in ['xAxisReferenceLine','y1AxisReferenceLine']:
    for item in o.get(key,[]):
        item['properties']['displayName']=txt('Full-period issue mean')
        item['properties']['dataLabelText']=txt('Value')
save(responses,d)
d=load(visual_path(responses,'bb31cd03b7a0a516e9e3'));pos(d,810,308,606,586)
title(d,'Recorded response mix by issue')
d['visual'].setdefault('objects',{})['categoryAxis'][0]['properties'].update(fontSize=lit('10D'),showAxisTitle=lit('false'))
save(responses,d)
text_box(responses,'refprioritynote',24,896,1392,48,['Priority #1: above both full-period issue means (2,562.56 volume; 2.75% late). Full-period fund access: 4,404 complaints; 3.43% late. Fixed baselines.'],size=10,ink=MUTED)

write(PAGES/'pages.json',dict(load(PAGES/'pages.json'),activePageName=overview))

# A uniform body face remains legible in the small reference-style panels.
for page in [overview,trends,responses]:
    for p in (PAGES/page/'visuals').glob('*/visual.json'):
        d=load(p)
        if d.get('isHidden') or d['visual']['visualType']!='textbox': continue
        for item in d['visual'].get('objects',{}).get('general',[]):
            for paragraph in item.get('properties',{}).get('paragraphs',[]):
                for run in paragraph.get('textRuns',[]):
                    style=run.get('textStyle',{})
                    point=float(style.get('fontSize','12pt').replace('pt',''))
                    if point<=12:
                        style['fontFamily']='Arial'
                        style['fontSize']='11pt' if d['name'] in ['refsourcefooter','refmeanfooter','refexposure','refprioritynote'] else '12pt'
        save(page,d)
print('Applied reference layout to Overview, Trends and Responses. Backup:',BACKUP)
