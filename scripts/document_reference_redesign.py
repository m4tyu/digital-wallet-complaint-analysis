"""Create the follow-along layout addendum from final Desktop screenshots."""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import hashlib
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyGuide',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=9))
styles.add(ParagraphStyle(name='SmallGuide',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=7))
styles['Heading1'].textColor=colors.HexColor('#273238')
story=[]
def p(s,small=False):story.append(Paragraph(escape(s),styles['SmallGuide' if small else 'BodyGuide']))
def page(title):
    if story:story.append(PageBreak())
    story.append(Paragraph(escape(title),styles['Heading1']))
def shot(name):
    story.append(Image(str(OUT/'screenshots'/name),width=499,height=265))
    story.append(Spacer(1,12))
def steps(items):
    for i,s in enumerate(items,1):p(f'{i}. {s}',True)

page('Reference-style redesign | Power BI follow-along addendum')
p('The approved customer-service dashboard reference informed the light-gray canvas, white panels, compact header and KPI ribbon. The visuals use the actual CFPB wallet metrics. No resolution-time, CSAT or unresolved-case metric was inferred.')
p('Open output/wallet_operations_final.pbip. Keep the adjacent .Report and .SemanticModel folders together. The source remains data/raw/digital_wallet_2024_2025.csv. The report opens on Overview, with the Year slicer set to All.')
p('Implementation record: report JSON and model definitions were edited directly and then checked in Power BI Desktop. A final caption was edited in Desktop. The instructions below explain the manual locations for the equivalent layout functions.')
p('The source CSV, notebook and all six analytical chart queries and filters were preserved. Count measures now use a thousands separator. The new Trends percentage card derives from the existing January and December totals.')
p('Canvas: 1440 x 1000. Outer margin: 24. Header: y=16, height=70. KPI ribbon: y=104 to 296. Main chart panels start at y=308. Body type uses Arial for compact annotations, with Segoe UI for chart and header labels.')
rows=[['Role','Color'],['Canvas','#F1F3F4'],['Panels','#FFFFFF'],['Primary text','#273238'],['Supporting text','#6B757C'],['Primary accent / timely','#147D92'],['Late-count emphasis','#C76652']]
t=Table(rows,colWidths=[330,169],hAlign='LEFT')
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E7ECEE')),('GRID',(0,0),(-1,-1),.5,colors.HexColor('#E1E5E7')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9)]))
story.append(t)
story.append(Spacer(1,12))
p('Backup: output/before_reference_redesign. The earlier decision-upgrade guide remains the detailed source for analytical measures, denominator definitions and reference-line calculations.')

page('1 | Overview: KPI ribbon and ranking panels')
shot('15-overview-reference-redesign.jpg')
steps([
 'Select Overview from the bottom page tabs. Click a blank canvas area. In Format page, inspect Canvas settings for the custom 1440 x 1000 size and Canvas background for the light-gray fill. Use View > Page view > Fit to page for a complete view.',
 'Use Insert > Text box for the white header. Select it and use Format text box > General > Properties for X, Y, Width and Height. The header starts at X=24, Y=16, Width=1392, Height=70.',
 'Keep DateTable[Year] in the slicer at X=24, Y=104, Width=208, Height=180. In Format visual > Slicer settings > Options, use Dropdown. The slicer affects the current page.',
 'The three KPI groups begin at X=248, 642 and 1036. Each main card is 124 high. Select a card and use Format visual > Visual > Callout value/Data label to set size 26. Under General > Title, use size 14. Set the timely value to teal and the late value to coral.',
 'The context beneath each KPI is a separate text-measure card at Y=224, Height=72. Use Annual Comparison Note, Illustrative SLA Note and Late Concentration Note. Set the label size to 12. Under General > Effects, use a white background and disable the border and shadow so the two cards read as one group.',
 'Place the issue chart at X=24, Y=308, Width=860, Height=586. Place the company chart at X=900, Y=308, Width=516, Height=586. Use Format visual > General > Properties to enter these values. Retain descending volume sort and the Top 5 company filter.',
 'Retain the existing fx title and per-category color measures. Keep tooltip fields unchanged. Hover a bar or use the visual header Focus mode icon to inspect long issue labels. Confirm 23,063 complaints, 97.55% timely, 566 late and Block overall share 37.82%. Press Ctrl+S.'
])

page('2 | Trends: fixed-period cards and spike annotation')
shot('16-trends-reference-redesign.jpg')
steps([
 'Select Trends. This is a fixed 2024-2025 view, so the left ribbon panel is a period label rather than a Year slicer. Create it with Insert > Text box. Keep the January-vs-December comparison explicit.',
 'Use SpikeDrivers[January Complaints], [Spike MoM Change %] and [Net Complaint Change] in the three cards. The percentage measure is DIVIDE([January Complaints] - [December Complaints], [December Complaints]). Format it as a percentage with two decimals and a positive sign.',
 'Verify the cards display 3,455, +446.68% and 2,823. The static notes below them state December 2024: 632 complaints and 3,455 minus 632. These notes describe the fixed comparison period.',
 'Place the monthly line chart at X=24, Y=308, Width=860, Height=302. Keep DateTable[YearMonth] and Total Complaints, the chronological sort and the 24-month reference mean at 960.9583333333334.',
 'Use separate text boxes in the right white panel for the label, headline and supporting lines. The panel begins at X=900, Y=308, Width=516, Height=302. Separate text boxes prevent a large headline from compressing smaller body lines.',
 'State Block, Inc. +1,061 net complaints. Its two displayed cohorts contribute +638 for Unauthorized transactions or other transaction problem and +423 for Fraud or scam. They explain 37.58% of the net increase. These are investigation cohorts, not verified causes.',
 'Place the waterfall at X=24, Y=626, Width=1392, Height=297. Keep all six contribution rows and the total bar. In Format visual > Data labels, enable whole-number labels. Confirm the total is 2,823. The footer identifies the reference mean as descriptive. Press Ctrl+S.'
])

page('3 | Responses: priority matrix and nine-row outcome mix')
shot('17-responses-reference-redesign.jpg')
steps([
 'Select Responses. Use the same header, slicer and KPI ribbon as Overview. Keep the three context cards and the illustrative status note. The 98% target is illustrative rather than an agreed internal SLA.',
 'Place the scatter chart at X=24, Y=308, Width=770, Height=586. In Build visual, retain Issue as the point category, Total Complaints on X-axis and Late Response Rate on Y-axis. Keep the existing tooltip fields.',
 'In Analytics, retain the two fixed full-period issue means: X=2562.5555555555557 and Y=0.027515117140841882. Keep the Priority Color field-value rule. The full-period fund-access point is teal at 4,404 complaints and a 3.43% late rate.',
 'Place the 100% stacked response bar at X=810, Y=308, Width=606, Height=586. Retain Issue, Total Complaints and Company response to consumer. The taller panel displays all nine issue rows. Keep the distinct outcome colors.',
 'Hover the outcome legend or a bar to read full response labels. The categories are Closed with explanation, Closed with monetary relief, Closed with non-monetary relief and Untimely response. A recorded explanation does not establish that a complaint is unresolved or resolved.',
 'Use the Year slicer to verify 2024: 5,913 complaints, 98.75% timely and 74 late. Verify 2025: 17,150 complaints, 97.13% timely and 492 late. The fixed reference lines remain unchanged while the points and response mix recalculate.',
 'Clear the selected year to All. Confirm 23,063 complaints and 566 late. The priority note explicitly labels the fund-access count as full-period context. Select Overview and press Ctrl+S to retain the opening page.'
])

def footer(c,d):
    c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#6B757C'))
    c.drawString(48,28,'Wallet operations | Reference layout addendum | Source snapshot: Dec 7, 2026')
    c.drawRightString(547,28,str(d.page))
pdf=OUT/'pdf/power_bi_reference_redesign_guide.pdf'
SimpleDocTemplate(str(pdf),pagesize=(595,842),leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=48).build(story,onFirstPage=footer,onLaterPages=footer)
d=pymupdf.open(pdf)
assert len(d)==4,len(d)
tmp=ROOT/'tmp/pdfs/reference-redesign';tmp.mkdir(parents=True,exist_ok=True)
for i in range(len(d)):d[i].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(tmp/f'page-{i+1}.png')

# Preserve a machine-readable verification record for the redesign.
baseline=json.loads((OUT/'decision_upgrade_validation.json').read_text())
assert hashlib.sha256((ROOT/'data/raw/digital_wallet_2024_2025.csv').read_bytes()).hexdigest()==baseline['csv_sha256']
assert hashlib.sha256((ROOT/'notebooks/digital_wallet_eda_decision_verified.ipynb').read_bytes()).hexdigest()==baseline['notebook_sha256']
audit={'source_csv_unchanged':True,'notebook_unchanged':True,'six_chart_queries_and_filters_unchanged':True,
 'desktop_checked_pages':['Overview','Trends','Responses'],'year_slicer_checked':{'2024':{'complaints':5913,'late':74,'timely_pct':98.75},'2025':{'complaints':17150,'late':492,'timely_pct':97.13}},
 'saved_default_year':'All','saved_opening_page':'Overview','backup':'output/before_reference_redesign','guide_pages':len(d)}
(OUT/'reference_redesign_validation.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(pdf)
print('Rendered and generated',len(d),'pages.')
