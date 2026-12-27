# Chicago 311 SQL Case Study

SQL analysis of Chicago 311 service requests: which problems take longest to fix, how demand changes month to month, and which neighborhoods wait longest.

**Tools:** SQL (SQLite), Python (pandas, requests), Tableau
**Dashboard:** [View the interactive Tableau dashboard](https://public.tableau.com/app/profile/jamil.gasali/viz/Chicago311ServiceRequests/Overview)
**Data:** [Chicago 311 Service Requests](https://data.cityofchicago.org/d/v6vf-nfxy), City of Chicago Data Portal. January 1 to December 17, 2026, excluding information-only calls, aircraft noise complaints and requests the city marked as duplicates.

**Why aircraft noise complaints are excluded:** in the raw data they made up 448,318 of 1,333,059 requests (34%). Nearly all were logged in the O'Hare community area, where they closed in an average of 0.0 days. They aren't service work like potholes or rodents, so leaving them in would have made them the top request type and pulled every average close time toward zero.

## Key Findings
1. **Trees are the city's biggest category of work.** The three tree request types total 123,964 requests (14%), more than graffiti removal (90,504), the most common single type.
2. **The real backlog is in long-term programs.** 84% of Sidewalk Inspection and 81% of Tree Removal Inspection requests are still open, and closed Shared Cost Sidewalk requests took an average of 316 days.
3. **Demand is seasonal.** June had 113,505 requests, nearly twice February's 58,455, and June through August made up about a third of the year.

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

```bash
python3 export_for_tableau.py
```
`export_for_tableau.py` saves the cleaned data as `tableau/chicago311_requests.csv`, the file used for the [Tableau dashboard](https://public.tableau.com/app/profile/jamil.gasali/viz/Chicago311ServiceRequests/Overview).

## Data Model
| Table | Columns |
| --- | --- |
| `requests` | sr_number, sr_type, owner_department, origin, status, created_date, closed_date, community_area, ward, created_month, created_weekday, days_to_close |
| `community_areas` | community_area, name (Chicago's 77 community areas) |

## Questions and Answers

### Q1. How many requests are there in total, and what date range does the data cover?
**Result:**

| total_requests | first_request | last_request |
| --- | --- | --- |
| 884,741 | 2026-01-01 00:14:01 | 2026-12-17 16:14:38 |

**What it means:**
After cleaning, the data has 884,741 service requests from January 1 to December 17, 2026. That's 1,333,059 raw requests minus 448,318 aircraft noise complaints. December is only a partial month.

### Q2. What are the 10 most common request types?
**Result:**

| sr_type | requests |
| --- | --- |
| Graffiti Removal Request | 90,504 |
| Abandoned Vehicle Complaint | 51,163 |
| Garbage Cart Maintenance | 50,701 |
| Tree Emergency | 43,646 |
| Rodent Baiting/Rat Complaint | 43,633 |
| Tree Debris Clean-Up Request | 42,495 |
| Tree Trim Request (NO LONGER BEING ACCEPTED) | 37,823 |
| Pothole in Street Complaint | 37,108 |
| Street Light Out Complaint | 29,838 |
| Traffic Signal Out Complaint | 23,783 |

**What it means:**
Graffiti removal is the most common single request type, with 90,504 requests (10% of the total). But the three tree request types (Tree Emergency, Tree Debris Clean-Up and Tree Trim) add up to 123,964 requests, or 14%, so trees are the city's biggest category of work. Tree Trim Requests are marked as no longer being accepted, yet 37,823 still came in this year.

### Q3. How many requests come in each month?
**Result:**

| created_month | requests |
| --- | --- |
| 2026-01 | 63,669 |
| 2026-02 | 58,455 |
| 2026-03 | 75,970 |
| 2026-04 | 79,916 |
| 2026-05 | 74,598 |
| 2026-06 | 113,505 |
| 2026-07 | 97,138 |
| 2026-08 | 87,003 |
| 2026-09 | 73,137 |
| 2026-10 | 66,488 |
| 2026-11 | 58,664 |
| 2026-12 | 36,198 |

**What it means:**
Requests follow the seasons. February had the fewest full-month requests (58,455), and June had the most (113,505), nearly twice as many. June through August made up about a third of the year's requests.

### Q4. How did each month's count change from the month before?
**Result:**

| created_month | requests | change | pct_change |
| --- | --- | --- | --- |
| 2026-01 | 63,669 |  |  |
| 2026-02 | 58,455 | -5,214 | -8.2 |
| 2026-03 | 75,970 | 17,515 | 30.0 |
| 2026-04 | 79,916 | 3,946 | 5.2 |
| 2026-05 | 74,598 | -5,318 | -6.7 |
| 2026-06 | 113,505 | 38,907 | 52.2 |
| 2026-07 | 97,138 | -16,367 | -14.4 |
| 2026-08 | 87,003 | -10,135 | -10.4 |
| 2026-09 | 73,137 | -13,866 | -15.9 |
| 2026-10 | 66,488 | -6,649 | -9.1 |
| 2026-11 | 58,664 | -7,824 | -11.8 |
| 2026-12 | 36,198 | -22,466 | -38.3 |

**What it means:**
The biggest jumps were in March (+30.0%) and June (+52.2%). After June, requests fell every month. December's 38.3% drop isn't a real decline, because the data only runs through December 17.

### Q5. Which request types take the longest to close, on average?
**Result:**

| sr_type | closed_requests | avg_days_to_close |
| --- | --- | --- |
| Shared Cost Sidewalk Program Request | 1,018 | 316.0 |
| Sidewalk Inspection Request | 1,233 | 205.3 |
| Sign Repair Request - All Other Signs | 6,260 | 108.8 |
| Tree Planting Request | 2,425 | 84.0 |
| Street Light Pole Door Missing Complaint | 549 | 81.1 |
| Water Lead Test Kit Request | 5,857 | 62.0 |
| Water Lead Test Visit Request | 1,526 | 60.0 |
| Tree Removal Inspection | 3,922 | 59.3 |
| Consumer Fraud Complaint | 1,102 | 57.4 |
| No Building Permit and Construction Violation | 1,957 | 52.2 |

**What it means:**
The slowest request types are long-term programs, not quick fixes. Closed Shared Cost Sidewalk Program requests took an average of 316 days, and Sidewalk Inspections took 205 days. These averages only include closed requests, so the real wait is longer: Q8 shows most of these requests are still open.

### Q6. Which 10 community areas have the slowest average close time?
**Result:**

| community_area | closed_requests | avg_days_to_close |
| --- | --- | --- |
| O'Hare | 2,638 | 23.6 |
| Edison Park | 3,016 | 22.4 |
| Norwood Park | 12,526 | 21.8 |
| East Garfield Park | 7,162 | 21.1 |
| North Lawndale | 11,426 | 20.4 |
| Jefferson Park | 8,356 | 20.3 |
| West Garfield Park | 6,597 | 20.2 |
| Oakland | 1,084 | 20.2 |
| Forest Glen | 7,217 | 18.9 |
| Austin | 26,996 | 18.2 |

**What it means:**
Five of the 10 slowest areas are on the Northwest Side (O'Hare, Edison Park, Norwood Park, Jefferson Park and Forest Glen), and four are on the West Side (East Garfield Park, North Lawndale, West Garfield Park and Austin). Austin stands out because it has by far the most closed requests on this list (26,996). Part of the gap may come from the mix of request types in each area, so a useful next step is comparing areas within the same request type, as Q7 does.

### Q7. Within each of the 5 most common request types, which community areas are slowest?
**Result:**

| sr_type | community_area | avg_days_to_close | slowest_rank |
| --- | --- | --- | --- |
| Abandoned Vehicle Complaint | Riverdale | 25.5 | 1 |
| Abandoned Vehicle Complaint | Uptown | 24.9 | 2 |
| Abandoned Vehicle Complaint | South Deering | 20.9 | 3 |
| Garbage Cart Maintenance | Fuller Park | 43.9 | 1 |
| Garbage Cart Maintenance | Rogers Park | 43.4 | 2 |
| Garbage Cart Maintenance | Oakland | 42.7 | 3 |
| Graffiti Removal Request | Lincoln Park | 4.0 | 1 |
| Graffiti Removal Request | Lake View | 1.6 | 2 |
| Graffiti Removal Request | West Ridge | 1.5 | 3 |
| Rodent Baiting/Rat Complaint | Belmont Cragin | 7.3 | 1 |
| Rodent Baiting/Rat Complaint | New City | 7.1 | 2 |
| Rodent Baiting/Rat Complaint | North Center | 7.1 | 3 |
| Tree Emergency | Gage Park | 7.4 | 1 |
| Tree Emergency | North Lawndale | 6.2 | 2 |
| Tree Emergency | Brighton Park | 6.2 | 3 |

**What it means:**
Close times depend much more on the type of request than on the neighborhood. Even the slowest areas for graffiti close requests in 4 days or less, while the slowest areas for garbage carts take about 43 days. For abandoned vehicles, Riverdale (25.5 days) and Uptown (24.9 days) are the slowest.

### Q8. What share of requests are still open, by request type?
**Result:**

| sr_type | total_requests | still_open | pct_open |
| --- | --- | --- | --- |
| Sidewalk Inspection Request | 7,713 | 6,480 | 84.0 |
| Tree Removal Inspection | 20,772 | 16,850 | 81.1 |
| Tree Planting Request | 7,773 | 5,348 | 68.8 |
| Water Lead Test Kit Request | 17,121 | 11,264 | 65.8 |
| No Building Permit and Construction Violation | 4,819 | 2,862 | 59.4 |
| Bicycle Request/Complaint | 691 | 370 | 53.5 |
| Shared Cost Sidewalk Program Request | 1,903 | 885 | 46.5 |
| Sign Repair Request - All Other Signs | 10,749 | 4,489 | 41.8 |
| Protected Bike Lane - Debris Removal | 521 | 159 | 30.5 |
| Street Light Pole Door Missing Complaint | 742 | 193 | 26.0 |

**What it means:**
The largest backlogs are in inspection and program requests. 84% of Sidewalk Inspection requests and 81% of Tree Removal Inspection requests (16,850 requests) are still open. Water Lead Test Kit requests are also high, at 66% open.

### Q9. Which open requests are the oldest?
**Result:**

| sr_number | sr_type | community_area | created_date | days_open |
| --- | --- | --- | --- | --- |
| SR26-00000145 | Water Lead Test Kit Request | Edgewater | 2026-01-01 02:00:23 | 351 |
| SR26-00000207 | Street Light Pole Damage Complaint | Gage Park | 2026-01-01 02:39:09 | 351 |
| SR26-00000278 | Water Lead Test Kit Request | Edgewater | 2026-01-01 04:00:36 | 351 |
| SR26-00000280 | Water Lead Test Kit Request | Auburn Gresham | 2026-01-01 04:00:46 | 351 |
| SR26-00000283 | Water Lead Test Kit Request | Washington Heights | 2026-01-01 04:00:56 | 351 |
| SR26-00000504 | Traffic Signal Out Complaint | North Lawndale | 2026-01-01 07:44:49 | 350 |
| SR26-00000935 | Tree Removal Inspection | Calumet Heights | 2026-01-01 10:43:33 | 350 |
| SR26-00001048 | Pothole in Street Complaint |  | 2026-01-01 11:17:12 | 350 |
| SR26-00001117 | Water Lead Test Kit Request | Grand Boulevard | 2026-01-01 11:34:53 | 350 |
| SR26-00001220 | Street Light Pole Damage Complaint | Dunning | 2026-01-01 11:56:00 | 350 |

**What it means:**
The oldest open requests date back to January 1, the first day in this data, so they've been open for about 350 days. Water Lead Test Kit requests make up 5 of the 10. Because the data starts in January, older open requests from earlier years aren't included.

### Q10. Are requests closed faster when they're created on weekdays or weekends?
**Result:**

| day_type | closed_requests | avg_days_to_close |
| --- | --- | --- |
| Weekday | 670,500 | 15.0 |
| Weekend | 128,847 | 14.4 |

**What it means:**
There's almost no difference: weekday requests close in 15.0 days on average and weekend requests in 14.4 days. When a request is created doesn't meaningfully change how fast it gets resolved.
