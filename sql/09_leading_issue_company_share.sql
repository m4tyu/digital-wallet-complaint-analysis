WITH complaints_count AS (
    SELECT
        issue,
        company,
        COUNT(*) AS complaint_count
    FROM digital_wallet_2024_2025
    GROUP BY issue, company
),
company_totals AS (
    SELECT
        *,
        SUM(complaint_count) OVER (
            PARTITION BY company
        ) AS company_total
    FROM complaints_count
)
SELECT
    issue,
    company,
    complaint_count,
    company_total,
    ROUND(
        100.0 * complaint_count / NULLIF(company_total, 0),
        2
    ) AS issue_share_within_company_pct
FROM company_totals
WHERE issue = 'Unauthorized transactions or other transaction problem'
  AND company IN ('Block, Inc.', 'Paypal Holdings, Inc')
ORDER BY issue_share_within_company_pct DESC, company;
