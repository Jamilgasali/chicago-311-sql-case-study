-- Chicago 311 SQL Case Study
-- Run all queries and fill README.md with the results:  python3 run_queries.py
--
-- Tables
--   requests(sr_number, sr_type, owner_department, origin, status,
--            created_date, closed_date, community_area, ward,
--            created_month, created_weekday, days_to_close)
--   community_areas(community_area, name)
--
-- Notes
--   status is 'Completed', 'Open' or 'Canceled'.
--   days_to_close is NULL for requests that are not closed.
--   The first and last months may be partial.


-- Q1. How many requests are there in total, and what date range does the data cover?
SELECT COUNT(*)          AS total_requests,
       MIN(created_date) AS first_request,
       MAX(created_date) AS last_request
FROM requests;


-- Q2. What are the 10 most common request types?
SELECT sr_type,
       COUNT(*) AS requests
FROM requests
GROUP BY sr_type
ORDER BY requests DESC
LIMIT 10;


-- Q3. How many requests come in each month?
SELECT created_month,
       COUNT(*) AS requests
FROM requests
GROUP BY created_month
ORDER BY created_month;


-- Q4. How did each month's count change from the month before?
WITH monthly AS (
    SELECT created_month, COUNT(*) AS requests
    FROM requests
    GROUP BY created_month
)
SELECT created_month,
       requests,
       requests - LAG(requests) OVER (ORDER BY created_month) AS change,
       ROUND(100.0 * (requests - LAG(requests) OVER (ORDER BY created_month))
             / LAG(requests) OVER (ORDER BY created_month), 1) AS pct_change
FROM monthly
ORDER BY created_month;


-- Q5. Which request types take the longest to close, on average?
-- (Only types with at least 500 closed requests, so rare types don't skew the list.)
SELECT sr_type,
       COUNT(*)                     AS closed_requests,
       ROUND(AVG(days_to_close), 1) AS avg_days_to_close
FROM requests
WHERE days_to_close IS NOT NULL
GROUP BY sr_type
HAVING COUNT(*) >= 500
ORDER BY avg_days_to_close DESC
LIMIT 10;


-- Q6. Which 10 community areas have the slowest average close time?
SELECT ca.name                        AS community_area,
       COUNT(*)                       AS closed_requests,
       ROUND(AVG(r.days_to_close), 1) AS avg_days_to_close
FROM requests r
JOIN community_areas ca ON r.community_area = ca.community_area
WHERE r.days_to_close IS NOT NULL
GROUP BY ca.name
ORDER BY avg_days_to_close DESC
LIMIT 10;


-- Q7. Within each of the 5 most common request types, which community areas are slowest?
-- (Top 3 slowest areas per type; areas need at least 30 closed requests of that type.)
WITH top_types AS (
    SELECT sr_type
    FROM requests
    GROUP BY sr_type
    ORDER BY COUNT(*) DESC
    LIMIT 5
),
area_times AS (
    SELECT r.sr_type,
           ca.name                        AS community_area,
           ROUND(AVG(r.days_to_close), 1) AS avg_days_to_close,
           RANK() OVER (PARTITION BY r.sr_type
                        ORDER BY AVG(r.days_to_close) DESC) AS slowest_rank
    FROM requests r
    JOIN community_areas ca ON r.community_area = ca.community_area
    WHERE r.sr_type IN (SELECT sr_type FROM top_types)
      AND r.days_to_close IS NOT NULL
    GROUP BY r.sr_type, ca.name
    HAVING COUNT(*) >= 30
)
SELECT sr_type, community_area, avg_days_to_close, slowest_rank
FROM area_times
WHERE slowest_rank <= 3
ORDER BY sr_type, slowest_rank;


-- Q8. What share of requests are still open, by request type?
-- (Only types with at least 500 requests.)
SELECT sr_type,
       COUNT(*)                                          AS total_requests,
       SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END) AS still_open,
       ROUND(100.0 * SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END)
             / COUNT(*), 1)                              AS pct_open
FROM requests
GROUP BY sr_type
HAVING COUNT(*) >= 500
ORDER BY pct_open DESC
LIMIT 10;


-- Q9. Which open requests are the oldest?
SELECT r.sr_number,
       r.sr_type,
       ca.name AS community_area,
       r.created_date,
       CAST(julianday('now') - julianday(r.created_date) AS INTEGER) AS days_open
FROM requests r
LEFT JOIN community_areas ca ON r.community_area = ca.community_area
WHERE r.status = 'Open'
ORDER BY r.created_date
LIMIT 10;


-- Q10. Are requests closed faster when they're created on weekdays or weekends?
SELECT CASE WHEN created_weekday IN ('Saturday', 'Sunday')
            THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       COUNT(*)                     AS closed_requests,
       ROUND(AVG(days_to_close), 1) AS avg_days_to_close
FROM requests
WHERE days_to_close IS NOT NULL
GROUP BY day_type;
