SELECT
    DATE_TRUNC('month', date_received)::date AS complaint_month,
    company,
    COUNT(*) AS monthly_complaints
FROM digital_wallet_2024_2025
WHERE issue = 'Unauthorized transactions or other transaction problem'
  AND company IN ('Block, Inc.', 'Paypal Holdings, Inc')
GROUP BY complaint_month, company
ORDER BY complaint_month ASC, company ASC;
