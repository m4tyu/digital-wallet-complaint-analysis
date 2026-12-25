from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf'
OUT.mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyGuide', fontName='Helvetica', fontSize=10, leading=15, spaceAfter=9))
styles.add(ParagraphStyle(name='CodeGuide', fontName='Courier', fontSize=8, leading=11, backColor=colors.HexColor('#edf2f6'), borderPadding=9, spaceAfter=12))
story = []

def p(text):
    story.append(Paragraph(escape(text), styles['BodyGuide']))

def code(text):
    story.append(Preformatted(text, styles['CodeGuide']))

def page(title, steps, formula=None):
    if story:
        story.append(PageBreak())
    story.append(Paragraph(escape(title), styles['Heading1']))
    for step in steps:
        p(step)
    if formula:
        code(formula)

page('Wallet complaint analysis | Follow-along guide', [
    'Power BI Desktop and Microsoft Excel PivotTables',
    'Project population: 23,063 published CFPB Mobile or digital wallet complaints received in 2024 and 2025. Source snapshot: December 7, 2026.',
    'Outcome: a verified Power BI model, charts for a one-page report, and a supporting Excel validation workbook. This guide teaches the build from the original CSV.',
    'Use the numbered steps in order. Finish each checkpoint before continuing. Save after each section. The guide uses English interface names. Menu names can vary slightly by Desktop or Excel version.',
    'Work in the local applications. Power BI Desktop is free. Use an existing licensed Excel installation for the PivotTable section. These steps do not require publishing to the Power BI service.',
    'The chart arrangement is provisional. Use your visual reference when choosing final positions, typography and colors. The analytical fields and checks remain applicable.',
    'Contents: 2 preparation; 3 CSV import; 4 Power Query; 5 date model; 6 measures; 7 percentage measures; 8 verification; 9 core charts; 10 response charts; 11 company comparison; 12 filters; 13 Excel import; 14 PivotTables; 15 Excel percentages; 16 final delivery and troubleshooting.',
    'Source notebook: https://colab.research.google.com/drive/1ZrIz5xitQVeHX7-hDbMGQgxJsyEb4bZJ',
])
page('2 | Prepare your files and workspace', [
    '1. Press Windows + E to open File Explorer. Click the address bar and enter C:\\Users\\Lenovo\\OneDrive\\Documents\\ChatGPT\\Analysis Project\\data\\raw. Press Enter.',
    '2. Confirm that digital_wallet_2024_2025.csv exists. Keep this file at its current location because Power BI stores the source path.',
    '3. Open Power BI Desktop from the Start menu. If it is absent, install the free Microsoft Power BI Desktop from Microsoft Store. Open a Blank report. Dismiss optional sign-in prompts if the application permits local work.',
    '4. Identify the top ribbon (Home, Insert, Modeling and View). The left navigation contains Report, Table/Data, and Model views. The right side contains Data, Visualizations and Filters panes. Icons and labels can vary by version.',
    '5. If a pane is hidden, inspect View > Panes. If your version uses on-object editing, select the chart and use Build a visual or Add data. The field assignments in this guide are the same as the Visualizations field wells.',
    '6. Save the report using File > Save as. Create an output folder in the project and name the file wallet_complaints.pbix. Use Ctrl + S regularly.',
    'Checkpoint: you have an empty saved report and know the CSV location. This guide keeps source column names with spaces, such as Date received. Do not replace them with the notebook names unless you also adjust the DAX formulas.',
])
page('3 | Import the CSV', [
    '1. On the Home ribbon, click Get data. Select Text/CSV. If it is not shown, click More, search for Text/CSV and click Connect.',
    '2. Browse to the data\\raw folder, select digital_wallet_2024_2025.csv and click Open.',
    '3. In the preview window, confirm the delimiter is Comma and that headers include Date received, Product, Sub-product, Issue, Company and Complaint ID.',
    '4. Choose Transform Data at the bottom of the preview. This opens Power Query Editor. Do not select Load yet.',
    '5. In the left Queries pane, right-click the imported query and choose Rename. Enter Complaints. The right Query Settings pane shows Applied Steps.',
    '6. Check Applied Steps for Changed Type. If it converted ZIP code or Complaint ID into numbers, remove this automatic step using its X. Source and Promoted Headers should remain as appropriate. If headers already appear correctly at Source, no extra header step is necessary.',
    '7. Select Complaint ID. Use Transform > Data Type > Text. Repeat for ZIP code. These are identifiers. A ZIP code can contain leading zeros or masked characters.',
    '8. Set Product, Sub-product, Issue, Sub-issue, Company, State, Tags, Submitted via, Company public response, Company response to consumer and Timely response? to Text. Hold Ctrl to select several column headers before setting Text.',
    'Checkpoint: the query is named Complaints, and identifier fields retain their text values.',
])
page('4 | Clean dates and profile the source', [
    '1. Select Date received. Set its type to Text if necessary. On Transform, choose Extract > First Characters and enter 10. Values should now look like 2024-01-01. Change the type to Date. This deliberately retains the calendar date in the source timestamp.',
    '2. Repeat the same sequence for Date sent to company. Use Replace current when prompted about a type change. Confirm there are no Error values.',
    '3. On View, enable Column quality, Column distribution and Column profile. At the bottom of the editor, click Column profiling based on top 1000 rows and choose the entire dataset. This avoids relying on a preview sample.',
    '4. Select Sub-issue and inspect its profile. All 23,063 values are missing in this extract. Keep this field as source evidence, but do not use it to claim a sub-issue breakdown.',
    '5. Inspect State. It has 541 missing values. Tags and Company public response are also largely missing. Leave unknown values visible when exploring these fields. Do not fill them with an inferred category.',
    '6. Use the filter arrow on Product to inspect the label Money transfer, virtual currency, or money service. Use Sub-product to inspect Mobile or digital wallet. Cancel the dialogs after inspection so the source population stays intact.',
    '7. Use Home > Close & Apply. Wait for the load to finish. In the Data pane, expand Complaints to inspect its columns.',
    'Checkpoint: no date-conversion errors. The dates span 2024-01-01 to 2025-12-31. We will verify the 23,063-row total with measures rather than rely on preview counts.',
])
page('5 | Create and connect the date table', [
    '1. On the top ribbon, select Modeling > New table. If Modeling is unavailable, switch to Report view first. A formula bar appears below the ribbon.',
    '2. Paste the DateTable expression below and press Enter. In the Data pane, a new table named DateTable appears.',
    '3. Select DateTable in the Data pane. Use Table tools > Mark as date table. Choose Date as the date column and confirm. In versions with Calendar options, inspect that menu for Date table settings.',
    '4. Expand DateTable, select YearMonth, then use Column tools > Sort by column > YearMonthSort. This ensures chronological labels rather than alphabetical month names.',
    '5. Click Model view on the left. Drag DateTable[Date] onto Complaints[Date received]. In the relationship dialog, select One to many (1:*) from DateTable to Complaints, Single cross-filter direction and Active. Click OK.',
    '6. Verify a line connects the two tables, with 1 on DateTable and * on Complaints. Use received date as the active timeline. Do not create a second active relationship to Date sent to company.',
], '''DateTable =
ADDCOLUMNS(
    CALENDAR(DATE(2024, 1, 1), DATE(2025, 12, 31)),
    "Year", YEAR([Date]),
    "YearMonth", FORMAT([Date], "yyyy-MM"),
    "YearMonthSort", YEAR([Date]) * 100 + MONTH([Date])
)''')
page('6 | Create the core measures', [
    '1. In the Data pane, right-click Complaints > New measure. Paste one formula at a time into the formula bar and press Enter. Repeat New measure for every formula below. A calculator icon identifies a measure.',
    '2. Select Total Complaints and set Measure tools > Format to Whole number, with a thousands separator. Repeat for all count measures.',
    '3. Do not create these as New column. A measure recalculates when the user filters by month, issue or company.',
    '4. Unknown Response Status includes rows with values other than Yes or No, including blanks. The actual extract has zero unknown timely statuses.',
], '''Total Complaints = COUNTROWS(Complaints)

Unique Complaint IDs = DISTINCTCOUNT(Complaints[Complaint ID])

Timely Complaints =
CALCULATE([Total Complaints], Complaints[Timely response?] = "Yes")

Late Complaints =
CALCULATE([Total Complaints], Complaints[Timely response?] = "No")

Known Response Status = [Timely Complaints] + [Late Complaints]

Unknown Response Status =
[Total Complaints] - [Known Response Status]

Timely Response % =
DIVIDE([Timely Complaints], [Known Response Status])''')
page('7 | Measures for shares and monthly movement', [
    '1. Create each formula below through Complaints > New measure. For percentages, choose Measure tools > Format > Percentage with 2 decimal places. DAX ratios below already return fractions. Do not multiply them by 100 when using Percentage format.',
    '2. Issue Share Within Company removes the issue filter while retaining the company and date filters. Company Share Within Issue removes the company filter while retaining issue and dates. Response Share Within Issue removes the response-type filter.',
    '3. These measures use ALL source values for the removed field. A company slicer therefore does not redefine Company Share Within Issue as a share among selected companies. Label it as an all-company denominator.',
    '4. The monthly measures use the active DateTable relationship. MoM % is blank if the prior-month count is zero or blank. January 2024 has no prior month within this analysis window.',
], '''Issue Share Within Company =
DIVIDE([Total Complaints],
    CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Issue])))

Company Share Within Issue =
DIVIDE([Total Complaints],
    CALCULATE([Total Complaints], REMOVEFILTERS(Complaints[Company])))

Response Share Within Issue =
DIVIDE([Total Complaints], CALCULATE([Total Complaints],
    REMOVEFILTERS(Complaints[Company response to consumer])))

Previous Month Complaints =
CALCULATE([Total Complaints],
    DATEADD(DateTable[Date], -1, MONTH))

MoM % =
DIVIDE([Total Complaints] - [Previous Month Complaints],
    [Previous Month Complaints])''')
page('8 | Validate the model before building charts', [
    '1. Switch to Report view. Click an empty part of the canvas. Select Card from Visualizations (or Insert > Visual gallery). Drag Total Complaints from Data to the card Values/Data field. It must show 23,063. If it shows 23K, set Format visual > Callout value > Display units to None.',
    '2. Create a second card using Unique Complaint IDs. It must also show 23,063. Different values mean duplicate or missing identifiers require investigation.',
    '3. Create cards for Timely Complaints and Late Complaints. Expect 22,497 and 566. Timely Response % should show 97.55%. Unknown Response Status should show 0.',
    '4. Insert a Table visual. Drag Issue and Total Complaints into its fields. Click the Total Complaints heading until sorted descending. The first issue must be Unauthorized transactions or other transaction problem with 7,418.',
    '5. Insert another Table. Add DateTable[YearMonth] and Total Complaints. Expect 24 month rows and a grand total of 23,063. January 2025 must show 3,455; December 2024 must show 632; February 2025 must show 1,319.',
    '6. If all months display 23,063, inspect the relationship. If months contain blanks, confirm Complaints[Date received] is Date without time. If totals are smaller, clear page/report filters and slicers using the eraser icon.',
    '7. Rename the current page Checks by double-clicking its tab at the bottom. Click the + beside the page tabs to create a separate Report page. Keep Checks for verification.',
])
page('9 | Build the core report charts', [
    '1. On the Report page, click an empty canvas area before inserting each new visual. Selecting an existing visual first can change its type instead of adding a new one.',
    '2. Monthly trend: select Line chart. Drag DateTable[YearMonth] to X-axis and Total Complaints to Y-axis. Use the visual ellipsis (...) > Sort by > YearMonth > Ascending. If using a Date field, choose Date rather than Date hierarchy. Set the title in Format visual > General > Title to Monthly wallet complaints.',
    '3. Leading issues: insert a Clustered bar chart. Drag Complaints[Issue] to Y-axis and Total Complaints to X-axis. Use (...) > Sort by > Total Complaints > Descending. Turn on Data labels under Format visual > Visual. Enlarge the chart enough to read full issue labels.',
    '4. Company breakdown: create another Clustered bar chart with Company on Y-axis and Total Complaints on X-axis. In Filters on this visual, open Company. Change filter type to Top N, enter 5, drag Total Complaints into By value and click Apply filter.',
    '5. Verify the company chart shows Block 8,723 and PayPal 6,387 at the top before any user filters. State in the title that the chart shows Top 5 companies by published complaint volume.',
    '6. Add a card for Total Complaints and another for Timely Response %. These cards will respond to the page slicers. Keep them near the charts while testing. Final chart positions will follow your visual reference.',
    '7. Do not import aggregated query outputs as additional complaint facts. This model uses the original complaint-level CSV. SQL remains the validated calculation reference; DAX enables interactive recalculation.',
])
page('10 | Build response and timeliness views', [
    '1. Insert a 100% stacked bar chart. Put Issue on Y-axis and Company response to consumer in Legend. Put Total Complaints on X-axis/Values. Each bar represents the response mix for one issue.',
    '2. Use Format visual > General > Title to label it Recorded company response mix by issue. Show a tooltip with Total Complaints so the user can inspect the count behind a segment.',
    '3. Build a supporting Table with Issue, Total Complaints, Late Complaints, Unknown Response Status and Timely Response %. Sort Late Complaints descending. The leading issue should have 153 late responses. Fund-access complaints should have 151.',
    '4. Select the table, then use Format visual > Cell elements if available to add data bars or background formatting to Late Complaints. Keep numbers visible.',
    '5. Verify response category totals on the Checks page using a Table with Company response to consumer and Total Complaints. Expect Closed with explanation 20,571; Closed with monetary relief 1,231; Closed with non-monetary relief 1,228; Untimely response 33.',
    '6. The 33 records labeled Untimely response in the response-category field differ from the 566 No values in Timely response?. These fields represent different recorded classifications. Keep their calculations separate.',
    '7. Add a text box from Insert > Text box with a short explanation that recorded response and timeliness require additional evidence to establish consumer resolution or satisfaction.',
])
page('11 | Reproduce the Q9 and Q10 comparison', [
    '1. Create a temporary Analysis page using the + button. Add a Company slicer using the Slicer visual and Complaints[Company]. Select Block, Inc. and Paypal Holdings, Inc. Use Ctrl + click for multiple selections if required.',
    '2. Insert a Table with Company, Total Complaints and Issue Share Within Company. In Filters on this visual, add Issue. Under Basic filtering select Unauthorized transactions or other transaction problem. Expect Block 3,291 and 37.73%; PayPal 1,813 and 28.39%.',
    '3. Insert a Matrix visual. Put DateTable[YearMonth] in Rows, Complaints[Company] in Columns and Total Complaints plus MoM % in Values. In Filters on this visual, select the same leading issue. This produces side-by-side monthly counts and changes.',
    '4. Confirm January 2024 has Block 28 and PayPal 40. February has 36 and 43. February MoM values should be 28.57% and 7.50%. Monthly counts must total 3,291 and 1,813 for the two company columns.',
    '5. For easier reading, select the Matrix. Under Format visual > Subtotals/Grand total, turn off column totals across companies if they distract from comparison. Retain the company count totals for validation. Interpret MoM at monthly rows; its grand total is a period-level calculation.',
    '6. Insert a Line chart with YearMonth on X-axis, Total Complaints on Y-axis and Company in Legend. Apply the same leading-issue visual filter. Expect a Block peak of 679 in January 2025 and a PayPal peak of 201 in December 2025.',
    '7. Use the Analysis page for exploration. Choose the most relevant comparison visual for the final one-page report after reviewing your reference.',
])
page('12 | Add filters, test interactions and save', [
    '1. On the Report page, add a Slicer with DateTable[Year]. Add another with Company. For compact controls, open Format visual > Slicer settings > Options > Style and choose Dropdown if available.',
    '2. Select the Company slicer and use the top ribbon Format > Edit interactions. Above each chart, choose the filter icon when it should respond. Choose None only when the visual should deliberately remain industry-wide, and label that behavior. Exit Edit interactions.',
    '3. Select Block alone. The Total Complaints card should show 8,723. Clear the slicer. It should return to 23,063. Select 2024: expect 5,913. Select 2025: expect 17,150. Clear both to restore the baseline.',
    '4. Click a bar in the issue chart and observe cross-filtering/highlighting. Click blank space to clear the selection. Check the Filters pane for visual-, page- and report-level restrictions if a result remains unexpectedly small.',
    '5. Add a text box with the scope: Published CFPB Mobile or digital wallet complaints, 2024-2025, snapshot December 7, 2026. Add a brief note that volumes lack customer and transaction denominators.',
    '6. Save with Ctrl + S. Reopen the PBIX and confirm visuals remain available. Use Home > Refresh only while the CSV remains at its stored path.',
    '7. When ready for portfolio delivery, use File > Export > Export to PDF if available in your version. Inspect the exported report for cut-off labels. Save a clear report screenshot for the README. Publication to an online service is a separate choice.',
])
page('13 | Excel: import and prepare the validation workbook', [
    '1. Open Excel > Blank workbook. Use File > Save as and save wallet_complaints_validation.xlsx in the project output folder.',
    '2. On the Data ribbon, choose Get Data > From File > From Text/CSV. Select the same original CSV. Click Transform Data in the preview.',
    '3. In Excel Power Query Editor, remove an automatic Changed Type step if it converts identifiers to numeric values. Set Complaint ID and ZIP code to Text. Keep categories as Text.',
    '4. For Date received and Date sent to company, set Text, choose Transform > Extract > First Characters > 10, then choose Date. This matches the Power BI date convention.',
    '5. Select Date received. Use Add Column > Date > Month > Start of Month. Rename the new column Complaint Month. Use Add Column rather than Transform here so Date received remains available.',
    '6. Choose Home > Close & Load > Close & Load To. Select Table and New worksheet. Click OK. Rename the worksheet Data by double-clicking its sheet tab.',
    '7. Click any cell in the imported table. On Table Design, change Table Name to ComplaintsData. Confirm there are 23,063 data rows in addition to the header. The final data row should be worksheet row 23,064 if the header starts at row 1.',
    '8. Avoid adding duplicate CSV imports. Subsequent PivotTables should all use ComplaintsData. Data > Refresh All refreshes the imported data and pivots after a source update.',
])
page('14 | Excel: build issue, company and monthly PivotTables', [
    '1. Click inside ComplaintsData. Choose Insert > PivotTable > From Table/Range. Confirm ComplaintsData is the source, select New Worksheet and click OK. Rename the sheet Issue Volume.',
    '2. In PivotTable Fields on the right, drag Issue to Rows and Complaint ID to Values. In Values, open the field dropdown > Value Field Settings > Count. Confirm Count of Complaint ID. The source IDs are unique and nonmissing, so Count equals complaint count.',
    '3. Right-click any count in the PivotTable > Sort > Largest to Smallest. Expect the leading issue at 7,418 and Grand Total at 23,063.',
    '4. Drag Complaint ID into Values a second time. Open its Value Field Settings > Show Values As > % of Grand Total. Click Number Format > Percentage > 2 decimals. Rename it Share of all complaints. The leading issue should show 32.16% (32.2% at one decimal).',
    '5. Repeat Insert > PivotTable from ComplaintsData on a new Company Volume sheet. Rows = Company; Values = Count of Complaint ID. Sort descending. Expect Block 8,723 and PayPal 6,387.',
    '6. Create a Monthly Trend PivotTable. Rows = Complaint Month; Values = Count of Complaint ID. If Excel groups dates into Years/Quarters automatically, right-click a date > Ungroup, then format dates as yyyy-mm using Ctrl + 1 > Custom.',
    '7. Confirm 24 month rows, January 2025 = 3,455, and Grand Total = 23,063. Select the pivot and choose PivotTable Analyze > PivotChart > Line > OK for a monthly trend chart.',
])
page('15 | Excel: response shares and company comparisons', [
    '1. Create a Response Mix PivotTable. Put Issue then Company response to consumer in Rows, and Complaint ID twice in Values. Keep the first as Count. For the second, open Value Field Settings > Show Values As > % of Parent Row Total. This uses the issue subtotal as the denominator.',
    '2. Under PivotTable Design, select Report Layout > Show in Tabular Form. If the percentages do not sum to 100% within an issue, verify Issue is the outer row field and response type the inner row field.',
    '3. Create a Timeliness PivotTable. Rows = Issue; Columns = Timely response?; Values = Count of Complaint ID. A second copy can use Show Values As > % of Row Total. In this snapshot all statuses are Yes/No, so the Yes percentage matches known-status timeliness. If unknown statuses appear after refresh, recalculate the denominator using Yes plus No only.',
    '4. Create a Company Issue Mix PivotTable. Rows = Company; Columns = Issue; Values = Count of Complaint ID. Add Complaint ID a second time with Show Values As > % of Row Total. Leave all issues in the pivot so the denominator stays the full company total. Locate the leading-issue column: Block 37.73%, PayPal 28.39%.',
    '5. Create a Leading Issue Monthly PivotTable. Rows = Complaint Month; Columns = Company; Values = Count of Complaint ID; Filters = Issue. Select only the leading issue in that report filter. In the Company column-label filter, select Block and PayPal.',
    '6. Add Complaint ID again to Values. Set Show Values As > % Difference From, Base field = Complaint Month, Base item = (previous). Format as Percentage with two decimals. February should show Block 28.57% and PayPal 7.50%. The first month has no comparison.',
    '7. To add slicers, click a pivot > PivotTable Analyze > Insert Slicer > Company > OK. Use Slicer > Report Connections to choose which pivots respond. Connect only pivots that should share the same analytical filters.',
])
page('16 | Finish, troubleshoot and explain the work', [
    '1. Cross-check SQL, Colab, Power BI and Excel using the same snapshot and date population. Baseline totals are 23,063 complaints, 9 issues, 24 months, 22,497 timely responses and 566 late responses.',
    '2. If counts duplicate, check that Power BI imported the complaint-level source only once. A Q5 summary repeats totals on monthly rows and cannot be summed like raw complaints. In Excel, verify the PivotTable range is ComplaintsData rather than a manually selected range with extra records.',
    '3. If a share is always 100%, inspect its denominator. Within-company issue share must retain all issues for that company in the denominator. If Excel filtering removes other issue columns before % of Row Total, the denominator changes.',
    '4. If DAX rejects separators, check your regional settings. Some installations require semicolons between function arguments. Keep commas inside quoted text unchanged. If a column is missing, compare the exact source header with the formula.',
    '5. If Power BI refresh cannot find the CSV, use Home > Transform data > Data source settings > Change Source and browse to its current location. Refresh, then rerun the baseline checks.',
    '6. Save the PBIX, XLSX and report screenshots. Add the notebook link, source snapshot date, metric definitions, three evidence-based findings and recommendations to the README. Keep the source limitations visible in both report and notebook.',
    '7. Practice explaining one SQL window denominator, the Q9 comparison, and the January 2025 spike. Explain the evidence that supports the recommendation and the information still needed before a process change.',
    'Microsoft reference pages, consulted for menu and modeling guidance:',
    'Date tables: https://learn.microsoft.com/power-bi/transform-model/desktop-date-tables',
    'Measures: https://learn.microsoft.com/power-bi/transform-model/desktop-tutorial-create-measures',
    'Date modeling: https://learn.microsoft.com/power-bi/guidance/model-date-tables',
    'These are procedural instructions, not screenshots captured from your installed application. Interface labels can differ. Match the named function or field well if your pane arrangement differs.',
])

def footer(canvas, doc):
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#526273'))
    canvas.drawString(42, 25, 'Wallet complaint analysis | Power BI + Excel guide')
    canvas.drawRightString(553, 25, f'{doc.page}')

doc = SimpleDocTemplate(str(OUT / 'power_bi_excel_step_by_step.pdf'), pagesize=(595,842), rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=44)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT / 'power_bi_excel_step_by_step.pdf')
