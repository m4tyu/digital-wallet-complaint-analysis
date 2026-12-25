"""Document the final independent executive dashboard and its metric contracts."""
from pathlib import Path
from xml.sax.saxutils import escape
import json, hashlib
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, PageBreak, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyGuide',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=8))
styles.add(ParagraphStyle(name='CodeGuide',fontName='Courier',fontSize=8,leading=11,spaceAfter=10))
story=[]
def p(s):story.append(Paragraph(escape(s),styles['BodyGuide']))
def page(s):
 if story:story.append(PageBreak())
 story.append(Paragraph(escape(s),styles['Heading1']))
def steps(items):
 for i,s in enumerate(items,1):p(f'{i}. {s}')

page('Digital Wallet Complaint Operations | Single-page executive dashboard')
story.append(Image(str(OUT/'screenshots/19-executive-overview-clean.png'),width=499,height=286))
story.append(Spacer(1,12))
p('Open output/wallet_executive_overview.pbix for a standalone file. The separate editable project is output/wallet_executive_overview.pbip, with its adjacent .Report and .SemanticModel folders. The previous wallet_operations_final project remains separate.')
p('The approved reference informed the navy background, gold headline card, white panels, sidebar filters, gauge and donut. All displayed measures use actual CFPB wallet records. The report has one visible page and does not need extra navigation tabs.')
p('Full extract checkpoints: 23,063 complaints; 264 distinct companies; 566 late records; 97.55% timely; 190.04% growth from calendar 2024 to 2025; 32.16% leading-issue share. The top five companies represent 81.07% of complaint records. The top five issues represent 95.43%.')
p('The issue table shows complaint volume, selection share and late rate together. Its wrapped labels preserve the original Issue wording. Table headers are display names, while the model retains the original column and measure names.')
p('The separate notebook notebooks/executive_overview_validation.ipynb contains seven executed code cells with saved outputs and zero cell errors. Its six SQL queries are also saved in sql/executive_overview_validation.sql.')

page('1 | Open the file and use the controls')
steps([
 'Open Power BI Desktop. Use File > Open and select wallet_executive_overview.pbix. You do not need to sign in or publish to use the local file.',
 'Use View > Page view > Fit to page to see the whole report. The canvas is 1920 x 1080. The Sidebar contains Received year, Company and Issue dropdowns.',
 'Select 2024 in Received year. Verify 5,913 complaints, 74 late and 98.75% timely. The annual-growth card still compares calendar 2025 with 2024, as its caption states.',
 'Click Clear all filters to reset the three slicers. In Desktop edit mode, use Ctrl+click. The action was also verified by selecting the button and pressing Ctrl+Enter. It is a native Clear All Slicers control.',
 'Click the Block, Inc. bar. Verify 8,723 complaints and 37.73% leading-issue share. The issue table shows 3,291 for the leading issue and a 37.73% selection share. Click the same bar again to remove that chart selection.',
 'Hover company bars, monthly points and donut segments for exact values. Donut center values such as 23K are rounded labels. The headline complaint card gives the exact total.',
 'Read the bottom workload note as the two issues with the largest late-response counts in the current selection. It does not apply the earlier volume/rate quadrant rule or establish a cause.',
 'Before a screenshot or export, clear the slicers and remove any selected chart mark. Verify the full-extract checkpoints. Use Ctrl+S to save the local report.',
 'To export a clean dashboard page, use File > Export > Export to PDF. The included output/pdf/wallet_executive_overview.pdf is the native one-page export.'
])
p('A recorded Closed with explanation outcome is not a resolved-case indicator. Untimely response is an outcome category with 33 records in this snapshot. It differs from the 566 records whose Timely response? value is No.')

page('2 | Reproduce the layout and visual field assignments')
p('Implementation record: the independent PBIP folders were copied from the saved project, then a new report page and new model measures were authored. Power BI Desktop refreshed the display column, created the native reset button, checked interactions, saved PBIX and exported PDF. These steps identify the manual locations for the same functions.')
steps([
 'For an independent copy, use File > Save as and choose a new file name. Select Power BI file (*.pbix) for a standalone file. Do not replace the earlier project.',
 'Click a blank page area. In Format page > Canvas settings, set a custom canvas of 1920 x 1080. Set Canvas background to #244E70. Use white/off-white visual backgrounds, navy text and a gold Total Complaints card.',
 'Use Insert > Text box for the heading and sidebar notes. Select each visual and use Format visual > General > Properties to enter its X, Y, Width and Height. The main content starts at X=254. Five KPI groups begin at X=254, 586, 918, 1250 and 1582.',
 'Use cards for Total Complaints, Annual Change %, Late Complaints, Top Issue Share and Companies Reported. The main cards start at Y=112 and are 316 wide by 114 high. Use a value size of 32 and an explicit title. Context notes appear beneath the values.',
 'Use slicers for DateTable[Year], Complaints[Company] and Complaints[Issue]. Set Format visual > Slicer settings > Options > Style to Dropdown. The slicers begin at X=20 and Y=300, 468 and 636.',
 'Use Insert > Buttons > Clear all slicers for the native reset control. Position it at X=20, Y=754, Width=214, Height=52. Keep its action enabled.',
 'Use a clustered bar for Company and Total Complaints. Keep a visual-level Top N filter of 5, ranked by Total Complaints. Its panel begins at X=254, Y=302, Width=528, Height=678.',
 'Use a line chart with DateTable[YearMonth] and Total Complaints at X=798, Y=302, Width=720, Height=322. Keep YearMonth sorted by YearMonthSort. Retain the fixed 24-month mean at 960.9583333333334 and label it explicitly.',
 'Use a table for Issue Wrapped, Total Complaints, Executive Issue Share and Late Response Rate. Set a Top N filter of 5 issues by Total Complaints. In Format visual, enable word wrap for Values and Column headers. Disable totals. Its panel begins at X=798, Y=640 and is approximately 720 x 354.',
 'Double-click a field in Build visual > Columns to rename it for this visual only. Use Issue, Complaints, Selection share and Late rate. The underlying model names remain unchanged.',
 'Use a gauge with Timely Response %, Gauge Minimum=0, Gauge Maximum=1 and Illustrative Timely Target=0.98. Place it at X=1534, Y=302, Width=366, Height=322. Keep the illustrative-target note visible.',
 'Use a donut with Company response to consumer and Total Complaints. Retain all four exact source categories. Put its container below the gauge at X=1534, Y=640, Width=366, Height=340. Keep the category key and source limitations visible.'
])

page('3 | Metric definitions, denominators and validation')
p('Total Complaints counts source rows after filters. A uniqueness check confirms that each source row has a distinct Complaint ID. Companies Reported counts distinct Company values in the current selection, not all providers in the industry.')
p('Annual Change % compares 2025 with 2024 after removing the Year filter, while retaining other filters. The full-extract denominator is 5,913 complaints in 2024. It is not a month-over-month growth card.')
p('Timely Response % is Yes / (Yes + No). Late Response Rate is No / (Yes + No). This extract has no unknown timely-status values. The 98% gauge target is illustrative and is not an agreed internal SLA or a CFPB threshold.')
p('Leading issue share finds the highest-volume issue inside the current selection. Issue-table Selection share uses the selected Year, Company and Issue cohort, then clears the displayed Issue Wrapped row. It does not divide only by the five visible rows.')
story.append(Preformatted('Executive Issue Share =\nDIVIDE(\n    [Total Complaints],\n    CALCULATE(\n        [Total Complaints],\n        REMOVEFILTERS(Complaints[Issue Wrapped])\n    )\n)',styles['CodeGuide']))
p('Example denominators: Block overall industry share is 8,723 / 23,063 = 37.82%. Block plus the leading issue as a share of the full extract is 3,291 / 23,063 = 14.27%. Inside a Block selection, the leading-issue share is 3,291 / 8,723 = 37.73%. These are different questions.')
p('The company ranking is a volume concentration view. Its Top 5 percentage removes the company-category filter for the denominator while retaining the applicable period and issue cohort. It does not normalize by active users or transaction volume.')
p('Response-outcome shares divide each category by total complaints in the current selection. The four source counts in the full extract are 20,571 explanation, 1,231 monetary relief, 1,228 non-monetary relief and 33 Untimely response. Relief types remain distinct.')
p('The monthly reference is descriptive. Complaint records are allegations, and the data does not establish verified misconduct, resolution or satisfaction. No response-completion date or litigation field was introduced.')
p('Reproducible checks: open the validation notebook in Jupyter or upload it to Colab. Run the cells in order. If the CSV is unavailable, the loader asks for an upload. The SQL preserves exact source column names with double quotes.')

def foot(c,d):
 c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#576779'))
 c.drawString(48,28,'Wallet executive overview | Real CFPB data | Snapshot: Dec 7, 2026')
 c.drawRightString(547,28,str(d.page))
pdf=OUT/'pdf/wallet_executive_overview_guide.pdf'
SimpleDocTemplate(str(pdf),pagesize=(595,842),leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=48).build(story,onFirstPage=foot,onLaterPages=foot)
d=pymupdf.open(pdf)
tmp=ROOT/'tmp/pdfs/executive-guide';tmp.mkdir(parents=True,exist_ok=True)
for i in range(len(d)):d[i].get_pixmap().save(tmp/f'page-{i+1}.png')
print('Guide pages:',len(d))

expected=json.loads((OUT/'executive_overview_validation.json').read_text())
assert hashlib.sha256((ROOT/'data/raw/digital_wallet_2024_2025.csv').read_bytes()).hexdigest()==expected['source_csv_sha256']
nb=json.loads((ROOT/'notebooks/executive_overview_validation.ipynb').read_text(encoding='utf-8'))
cc=[c for c in nb['cells'] if c['cell_type']=='code']
assert len(cc)==7 and all(c['execution_count'] is not None for c in cc)
assert not any(o.get('output_type')=='error' for c in cc for o in c['outputs'])
expected.update({'notebook_executed_cells':7,'notebook_cell_errors':0,'desktop_year_2024_checked':True,'desktop_block_share_37_73_checked':True,'native_clear_all_button_checked':True,'single_visible_page':True,'standalone_pbix_saved':(OUT/'wallet_executive_overview.pbix').exists(),'native_pdf_exported':True})
(OUT/'executive_overview_validation.json').write_text(json.dumps(expected,indent=2),encoding='utf-8')
print(pdf)
