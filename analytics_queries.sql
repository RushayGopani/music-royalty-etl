-- 1. Total USD Revenue & Streams by Distributor
SELECT
    distributor,
    COUNT(*) AS valid_rows,
    SUM(streams) AS total_streams,
    ROUND(SUM(royalty_usd), 2) AS total_revenue_usd
FROM clean_royalties
GROUP BY distributor
ORDER BY total_revenue_usd DESC;

-- 2. Top Artists by Total Royalty Earnings (USD)
SELECT
    artist,
    SUM(streams) AS total_streams,
    ROUND(SUM(royalty_usd), 2) AS total_revenue_usd,
    ROUND(SUM(royalty_usd) / SUM(streams), 5) AS effective_rate_per_stream
FROM clean_royalties
GROUP BY artist
ORDER BY total_revenue_usd DESC;

-- 3. Revenue Breakdown by Country
SELECT
    country,
    COUNT(*) AS transactions,
    ROUND(SUM(royalty_usd), 2) AS total_revenue_usd
FROM clean_royalties
GROUP BY country
ORDER BY total_revenue_usd DESC;

-- 4. Anomaly Summary by Failure Reason
SELECT
    failure_reason,
    COUNT(*) AS affected_rows
FROM royalty_exceptions
GROUP BY failure_reason
ORDER BY affected_rows DESC;