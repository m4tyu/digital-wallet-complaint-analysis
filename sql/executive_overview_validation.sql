-- 1. Population and coverage
SELECT COUNT(*) AS complaints,
       COUNT(DISTINCT "Complaint ID") AS unique_ids,
       COUNT(DISTINCT "Company") AS companies,
       COUNT(DISTINCT "Issue") AS issues,
       MIN(SUBSTR("Date received",1,10)) AS first_date,
       MAX(SUBSTR("Date received",1,10)) AS last_date,
       COUNT(DISTINCT SUBSTR("Date received",1,7)) AS months
FROM complaints;

-- 2. Annual volume and response performance
SELECT SUBSTR("Date received",1,4) AS received_year,
       COUNT(*) AS complaints,
       COUNT(*) FILTER (WHERE "Timely response?"='Yes') AS timely,
       COUNT(*) FILTER (WHERE "Timely response?"='No') AS late,
       COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')) AS known_statuses,
       ROUND(100.0 * COUNT(*) FILTER (WHERE "Timely response?"='Yes') /
             NULLIF(COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')),0),2) AS timely_pct
FROM complaints GROUP BY 1 ORDER BY 1;

-- 3. Company concentration
WITH company_counts AS (
 SELECT "Company" AS company, COUNT(*) AS complaint_count
 FROM complaints GROUP BY "Company"
), totals AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total FROM company_counts
)
SELECT *, ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS share_pct
FROM totals ORDER BY complaint_count DESC, company ASC LIMIT 5;

-- 4. Leading issues, volume and late rate
WITH issue_counts AS (
 SELECT "Issue" AS issue, COUNT(*) AS complaint_count,
        COUNT(*) FILTER (WHERE "Timely response?"='No') AS late_count,
        COUNT(*) FILTER (WHERE "Timely response?" IN ('Yes','No')) AS known_statuses
 FROM complaints GROUP BY "Issue"
), totals AS (
 SELECT *, SUM(complaint_count) OVER () AS extract_total FROM issue_counts
)
SELECT issue, complaint_count,
       ROUND(100.0*complaint_count/NULLIF(extract_total,0),2) AS share_pct,
       late_count,
       ROUND(100.0*late_count/NULLIF(known_statuses,0),2) AS late_rate_pct
FROM totals ORDER BY complaint_count DESC, issue ASC LIMIT 5;

-- 5. Monthly history
SELECT SUBSTR("Date received",1,7) AS complaint_month,
       COUNT(*) AS monthly_complaints
FROM complaints GROUP BY 1 ORDER BY 1;

-- 6. Recorded response outcomes
SELECT "Company response to consumer" AS response_outcome,
       COUNT(*) AS complaint_count,
       ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),2) AS share_pct
FROM complaints GROUP BY 1 ORDER BY complaint_count DESC, response_outcome;