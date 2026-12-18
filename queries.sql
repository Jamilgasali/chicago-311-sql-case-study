-- Chicago 311 SQL Case Study
-- Write one query under each question, run it, then copy the result and
-- your 2-3 sentence answer into README.md.
--
-- Tables
--   requests(sr_number, sr_type, owner_department, origin, status,
--            created_date, closed_date, community_area, ward,
--            created_month, created_weekday, days_to_close)
--   community_areas(community_area, name)
--
-- Notes
--   status is 'Completed', 'Open' or 'Canceled'.
--   days_to_close is empty (NULL) for requests that are not closed.
--   The first and last months may be partial, so keep that in mind for Q3-Q4.


-- Q1. How many requests are there in total, and what date range does the data cover?
-- Concepts: COUNT, MIN, MAX


-- Q2. What are the 10 most common request types?
-- Concepts: GROUP BY, ORDER BY, LIMIT


-- Q3. How many requests come in each month?
-- Concepts: GROUP BY created_month


-- Q4. How did each month's count change from the month before?
-- Concepts: CTE (WITH), LAG() window function


-- Q5. Which request types take the longest to close, on average?
-- Concepts: AVG, WHERE days_to_close IS NOT NULL, HAVING (ignore types with very few requests)


-- Q6. Which 10 community areas have the slowest average close time?
-- Concepts: JOIN community_areas, AVG, ORDER BY


-- Q7. Within each request type, which community areas are slowest?
-- Concepts: RANK() OVER (PARTITION BY ... ORDER BY ...), CTE, filter on the rank


-- Q8. What share of requests are still open, by request type?
-- Concepts: SUM(CASE WHEN ...), percentage = 100.0 * part / total


-- Q9. Which open requests are the oldest?
-- Concepts: WHERE status = 'Open', ORDER BY created_date, LIMIT


-- Q10. Are requests closed faster when they're created on weekdays or weekends?
-- Concepts: CASE WHEN created_weekday IN ('Saturday', 'Sunday'), AVG
