SELECT Issue, COUNT(*) AS complaint_count
FROM digital_wallet_2024_2025
GROUP BY Issue
ORDER BY complaint_count DESC, Issue ASC;
