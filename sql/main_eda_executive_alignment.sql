-- 14A. KPI population, annual comparison and timeliness
WITH totals AS (
 SELECT COUNT(*) AS total_complaints,
        COUNT(DISTINCT complaint_id) AS unique_ids,
        COUNT(DISTINCT company) AS companies_reported,
        COUNT(DISTINCT issue) AS distinct_issues,
        COUNT(DISTINCT DATE_TRUNC('month',date_received)) AS months,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses,
        COUNT(*) FILTER (WHERE EXTRACT(YEAR FROM date_received)=2024) AS complaints_2024,
        COUNT(*) FILTER (WHERE EXTRACT(YEAR FROM date_received)=2025) AS complaints_2025
 FROM digital_wallet_2024_2025
)
SELECT *, total_complaints-known_statuses AS unknown_statuses,
       ROUND(100.0*timely_count/NULLIF(known_statuses,0),2) AS timely_pct,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_pct,
       ROUND(100.0*(complaints_2025-complaints_2024)/NULLIF(complaints_2024,0),2) AS annual_change_pct
FROM totals;

-- 14B. Top-five company concentration and coverage
WITH company_counts AS (
 SELECT company, COUNT(*) AS complaint_count,
        COUNT(DISTINCT DATE_TRUNC('month',date_received)) AS months_active
 FROM digital_wallet_2024_2025 GROUP BY company
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (ORDER BY complaint_count DESC,company ASC) AS company_rank
 FROM company_counts
), context AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total,
        SUM(CASE WHEN company_rank<=5 THEN complaint_count ELSE 0 END) OVER () AS top5_count
 FROM ranked
)
SELECT company_rank,company,complaint_count,months_active,extract_total,
       ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS company_share_pct,
       ROUND(100.0*top5_count/NULLIF(extract_total,0),2) AS top5_coverage_pct
FROM context WHERE company_rank<=5 ORDER BY company_rank;

-- 14C. Executive issue table: volume, selection share and late rate
WITH issue_counts AS (
 SELECT issue, COUNT(*) AS complaint_count,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM digital_wallet_2024_2025 GROUP BY issue
), ranked AS (
 SELECT *, ROW_NUMBER() OVER (ORDER BY complaint_count DESC,issue ASC) AS issue_rank
 FROM issue_counts
), context AS (
 SELECT *, SUM(complaint_count) OVER () AS selection_total,
        SUM(CASE WHEN issue_rank<=5 THEN complaint_count ELSE 0 END) OVER () AS top5_count
 FROM ranked
)
SELECT issue_rank,issue,complaint_count,selection_total,
       ROUND(100.0*complaint_count/NULLIF(selection_total,0),2) AS selection_share_pct,
       late_count,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_rate_pct,
       ROUND(100.0*top5_count/NULLIF(selection_total,0),2) AS top5_coverage_pct
FROM context WHERE issue_rank<=5 ORDER BY issue_rank;

-- 14D. Response-outcome donut: counts and shares
SELECT company_response_to_consumer AS response_outcome,
       COUNT(*) AS complaint_count,
       SUM(COUNT(*)) OVER () AS selection_total,
       ROUND(100.0*COUNT(*)/NULLIF(SUM(COUNT(*)) OVER (),0),2) AS share_pct
FROM digital_wallet_2024_2025
GROUP BY company_response_to_consumer
ORDER BY complaint_count DESC,response_outcome ASC;

-- 14E. Year-filter validation and company coverage
WITH base AS (
 SELECT *, EXTRACT(YEAR FROM date_received)::INTEGER AS received_year
 FROM digital_wallet_2024_2025
), annual AS (
 SELECT received_year,COUNT(*) AS complaint_count,COUNT(DISTINCT company) AS companies_reported,
        COUNT(*) FILTER (WHERE timely_response='No') AS late_count,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM base GROUP BY received_year
), issues AS (
 SELECT received_year,issue,COUNT(*) AS issue_count,
        ROW_NUMBER() OVER (PARTITION BY received_year ORDER BY COUNT(*) DESC,issue ASC) AS issue_rank
 FROM base GROUP BY received_year,issue
)
SELECT a.received_year,a.complaint_count,a.companies_reported,a.late_count,
       ROUND(100.0*a.timely_count/NULLIF(a.known_statuses,0),2) AS timely_pct,
       i.issue AS leading_issue,i.issue_count,
       ROUND(100.0*i.issue_count/NULLIF(a.complaint_count,0),2) AS leading_issue_share_pct
FROM annual a JOIN issues i USING (received_year)
WHERE i.issue_rank=1 ORDER BY a.received_year;

-- 14F. Selected-cohort and peak-month examples
WITH cohorts AS (
 SELECT 'All complaints' AS cohort,* FROM digital_wallet_2024_2025
 UNION ALL
 SELECT 'Year = 2024' AS cohort,* FROM digital_wallet_2024_2025
 WHERE EXTRACT(YEAR FROM date_received)=2024
 UNION ALL
 SELECT 'Company = Block, Inc.' AS cohort,* FROM digital_wallet_2024_2025
 WHERE company='Block, Inc.'
 UNION ALL
 SELECT 'Issue = Fraud or scam' AS cohort,* FROM digital_wallet_2024_2025
 WHERE issue='Fraud or scam'
), totals AS (
 SELECT cohort,COUNT(*) AS complaint_count,COUNT(DISTINCT company) AS companies_reported,
        COUNT(*) FILTER (WHERE timely_response='Yes') AS timely_count,
        COUNT(*) FILTER (WHERE timely_response IN ('Yes','No')) AS known_statuses
 FROM cohorts GROUP BY cohort
), issues AS (
 SELECT cohort,issue,COUNT(*) AS issue_count,
        ROW_NUMBER() OVER (PARTITION BY cohort ORDER BY COUNT(*) DESC,issue ASC) AS issue_rank
 FROM cohorts GROUP BY cohort,issue
), months AS (
 SELECT cohort,DATE_TRUNC('month',date_received)::DATE AS complaint_month,COUNT(*) AS monthly_complaints,
        ROW_NUMBER() OVER (PARTITION BY cohort ORDER BY COUNT(*) DESC,DATE_TRUNC('month',date_received) ASC) AS month_rank
 FROM cohorts GROUP BY cohort,DATE_TRUNC('month',date_received)
)
SELECT t.cohort,t.complaint_count,t.companies_reported,
       ROUND(100.0*t.timely_count/NULLIF(t.known_statuses,0),2) AS timely_pct,
       i.issue AS leading_issue,i.issue_count,
       ROUND(100.0*i.issue_count/NULLIF(t.complaint_count,0),2) AS leading_issue_share_pct,
       m.complaint_month AS peak_month,m.monthly_complaints AS peak_complaints
FROM totals t JOIN issues i USING (cohort) JOIN months m USING (cohort)
WHERE i.issue_rank=1 AND m.month_rank=1 ORDER BY t.cohort;

-- 14G. Company-share denominator reconciliation
WITH company_counts AS (
 SELECT company,COUNT(*) AS company_complaints,
        COUNT(*) FILTER (WHERE issue='Unauthorized transactions or other transaction problem') AS leading_issue_complaints
 FROM digital_wallet_2024_2025 GROUP BY company
), context AS (
 SELECT *,SUM(company_complaints) OVER () AS extract_total FROM company_counts
)
SELECT company,company_complaints,leading_issue_complaints,extract_total,
       ROUND(100.0*company_complaints/NULLIF(extract_total,0),2) AS company_overall_share_pct,
       ROUND(100.0*leading_issue_complaints/NULLIF(company_complaints,0),2) AS leading_issue_within_company_pct,
       ROUND(100.0*leading_issue_complaints/NULLIF(extract_total,0),2) AS company_leading_issue_full_extract_pct
FROM context WHERE company IN ('Block, Inc.','Paypal Holdings, Inc')
ORDER BY company_complaints DESC,company ASC;