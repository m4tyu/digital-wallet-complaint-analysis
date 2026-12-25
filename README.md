# Digital Wallet Complaint Operations Analysis (2024–2025)

A portfolio data analytics project designed for a **Customer Operations Manager** at a digital payments business to decide which mobile or digital wallet complaint issues deserve investigation and operational action first.

![Digital Wallet Complaint Operations Dashboard](output/screenshots/executive-overview.png)

## Business Decision & Scope

- **Core Decision:** Which mobile or digital wallet complaint issues should Customer Operations investigate and address first?
- **Data Source:** Public [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) (extracted December 7, 2026).
- **Scoped Segment:** `Mobile or digital wallet` sub-product under `Money transfer, virtual currency, or money service`—selected to keep the analysis focused on a single coherent payments product rather than mixing unrelated services like check cashing or virtual currency.
- **Coverage:** January 1, 2024 – December 31, 2025 (`23,063` complaints, `23,063` unique complaint IDs, `264` companies, `9` issues, all `24` calendar months populated).

---

## Executive Findings & Recommended Actions

### 1. Prioritize `Unauthorized transactions or other transaction problem` (#1 by volume and late-response count)
- **Evidence:** Accounts for **7,418 complaints (32.16% share)** and **153 late responses** (the highest late-response workload of any issue, at a `2.06%` late rate).
- **Caveat:** Because `"other transaction problem"` is bundled into this category, the label alone lacks root-cause specificity.
- **Recommended Action:** Segment this bucket by `Sub-issue` and company-level narratives before launching remediation so ops teams separate unauthorized access claims from failed/delayed P2P or settlement errors.

### 2. Escalate `Trouble accessing funds in your mobile or digital wallet` for SLA & queue triage
- **Evidence:** Ranks #3 in volume (**4,404 complaints, 19.10% share**) but has the **highest late-response rate among top issues at 3.43%** (**151 late responses**). Together with *Unauthorized transactions*, these two issues generate **53.71% (304 of 566)** of all late responses.
- **Recommended Action:** Audit queue routing and escalation handoffs for fund-access holds/freezes, where response delays are disproportionately high relative to total volume.

### 3. Investigate the January 2025 spike and company concentration (`Block, Inc.` & `Paypal Holdings, Inc`)
- **Evidence:** Annual volume surged **+190.04%** from `5,913` complaints in 2024 to `17,150` in 2025, driven by a sharp **January 2025 peak of 3,455 complaints** (vs. `632` in Dec 2024 and a 24-month mean of `961`; net spike `+2,823`, with the top two company-issue pairs contributing `37.58%` of the net increase). Five companies represent **81.07%** of all complaints, led by **Block, Inc. (`8,723`, `37.82%`)** and **Paypal Holdings, Inc (`6,387`)**.
- **Recommended Action:** Separate baseline operations capacity from acute incident response by reviewing January 2025 company-issue drivers, while remembering that raw company counts reflect volume rather than customer-normalized complaint rates.

---

## Metric Definitions

| Metric | Definition |
| :--- | :--- |
| **Published complaints** | `COUNT(DISTINCT "Complaint ID")` (`23,063` total; 1 row = 1 complaint) |
| **2025 vs 2024 change** | `(Complaints_2025 - Complaints_2024) / Complaints_2024` (`+190.04%`) |
| **Leading issue share** | `Top Issue Complaints / Total Selected Complaints` (`32.16%`) |
| **Timely response rate** | `Timely ('Yes') / (Timely ('Yes') + Late ('No'))` (`97.55%`, `22,497 / 23,063`) |
| **Late response rate** | `Late ('No') / (Timely ('Yes') + Late ('No'))` (`2.45%`, `566 / 23,063`) |
| **Recorded response outcomes** | Distribution across CFPB's 4 actual categories: *Closed with explanation* (`89.19%`), *Closed with monetary relief* (`5.34%`), *Closed with non-monetary relief* (`5.32%`), *Untimely response* (`0.14%`) |

---

## Limitations & Analytical Guardrails

- **No customer or transaction denominator:** Raw complaint counts cannot be interpreted as complaint rates per customer; larger operators (e.g., Block, Inc., PayPal) naturally attract higher raw volume.
- **Timely response ≠ resolution:** A `97.55%` timely response rate only means companies replied within CFPB's reporting window; `89.19%` of complaints closed with explanation only, which does not establish customer satisfaction or financial relief.
- **Allegations, not verified misconduct:** CFPB records reflect consumer-submitted complaints.
- **Bundled issue labels:** Categories like `"Unauthorized transactions or other transaction problem"` combine distinct operational failure modes and require sub-issue breakdown before root-cause engineering fixes.

---

## Interview Walkthrough (Explaining Without AI)

- **How I framed the analysis:** Instead of ranking issues by raw volume alone, I combined **volume (workload)**, **monthly spike behavior (acute vs. baseline)**, **company concentration**, and **late-response rate (operational strain)** to separate high-volume issues from issues causing disproportionate SLA delays.
- **SQL approach:** Used SQLite/DuckDB CTEs and window functions (`SUM(...) OVER ()` for segment/issue shares, `COUNT(*) FILTER (WHERE ...)` for timely vs. late rates, and month-over-month decomposition for the Jan 2025 spike) with explicit `NULLIF(..., 0)` guards.
- **Dashboard design:** Built a single-page Power BI executive overview (`wallet_executive_overview.pbip` / `.pbix`) with KPI cards, dynamic insight titles, Top 5 company/issue breakdowns, a 24-month trend with mean reference line, and explicit data caveats in the left rail.

---

## Reproduce the Project

1. **Data Inspection & Download (Python 3.12 standard library):**
   - `python scripts/inspect_cfpb.py` — checks CFPB product metadata and coverage.
   - `python scripts/download_cfpb.py` — downloads and validates `data/raw/digital_wallet_2024_2025.csv` against `data/inspection/coverage.json` (`sha256: 349570b33bb7bd7539d361066934b553d58cb434176472ca6fd65b6955167e3b`).
2. **SQL Analysis & Validation (`sql/`):**
   - Exploratory queries (`01_issue_volume.sql` – `12_issue_prioritization.sql`) target `digital_wallet_2024_2025` (used in `notebooks/digital_wallet_eda.ipynb` via DuckDB).
   - Dashboard validation queries (`sql/executive_overview_validation.sql`) run in DuckDB or SQLite against the `complaints` table.
3. **Power BI Dashboard (`output/`):**
   - Open `output/wallet_executive_overview.pbip` (or `output/wallet_executive_overview.pbix`) in Power BI Desktop.

## Project Structure

- `scripts/`: Reproducible CFPB API metadata inspection (`inspect_cfpb.py`) and validated CSV download (`download_cfpb.py`)
- `sql/`: Reproducible analytical and dashboard validation SQL queries
- `notebooks/`: Exploratory DuckDB/Python notebooks (`notebooks/digital_wallet_eda.ipynb`)
- `data/inspection/`: Source metadata and coverage checks (`coverage.json`)
- `docs/`: Source inspection notes (`docs/source-inspection.md`) and reasoning workbook (`docs/analysis-workbook.md`)
- `output/`: Power BI project (`wallet_executive_overview.pbip`), `.pbix`, validation JSONs, and dashboard screenshots
