# Chicago 311 SQL Case Study

SQL analysis of Chicago 311 service requests: which problems take longest to fix, how demand changes month to month, and which neighborhoods wait longest.

**Tools:** SQL (SQLite), Python (pandas, requests)
**Data:** [Chicago 311 Service Requests](https://data.cityofchicago.org/d/v6vf-nfxy), City of Chicago Data Portal. Last 12 months, excluding information-only calls and requests the city marked as duplicates.

## Key Findings
_(Write your 3 most interesting results here when you're done.)_

1.
2.
3.

## How to Run
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 pipeline.py
```
`pipeline.py` downloads the data and creates `chicago311.db`.

```bash
python3 run_queries.py
```
`run_queries.py` runs every query in [`queries.sql`](queries.sql) and writes the results into this README. You can also open `chicago311.db` in [DB Browser for SQLite](https://sqlitebrowser.org) and run the queries one at a time.

## Data Model
| Table | Columns |
| --- | --- |
| `requests` | sr_number, sr_type, owner_department, origin, status, created_date, closed_date, community_area, ward, created_month, created_weekday, days_to_close |
| `community_areas` | community_area, name (Chicago's 77 community areas) |

## Questions and Answers

### Q1. How many requests are there in total, and what date range does the data cover?
**Result:**

**What it means:**

### Q2. What are the 10 most common request types?
**Result:**

**What it means:**

### Q3. How many requests come in each month?
**Result:**

**What it means:**

### Q4. How did each month's count change from the month before?
**Result:**

**What it means:**

### Q5. Which request types take the longest to close, on average?
**Result:**

**What it means:**

### Q6. Which 10 community areas have the slowest average close time?
**Result:**

**What it means:**

### Q7. Within each of the 5 most common request types, which community areas are slowest?
**Result:**

**What it means:**

### Q8. What share of requests are still open, by request type?
**Result:**

**What it means:**

### Q9. Which open requests are the oldest?
**Result:**

**What it means:**

### Q10. Are requests closed faster when they're created on weekdays or weekends?
**Result:**

**What it means:**
