# Chicago 311 SQL Case Study

SQL analysis of Chicago 311 service requests: which problems take longest to fix, how demand changes month to month, and which neighborhoods wait longest.

**Tools:** SQL (SQLite), Python (pandas, requests)
**Data:** [Chicago 311 Service Requests](https://data.cityofchicago.org/d/v6vf-nfxy), City of Chicago Data Portal. Last 12 months, excluding information-only calls, aircraft noise complaints and requests the city marked as duplicates.

**Why aircraft noise complaints are excluded:** in the raw data they made up 448,318 of 1,333,059 requests (34%). Nearly all were logged in the O'Hare community area, where they closed in an average of 0.0 days. They aren't service work like potholes or rodents, so leaving them in would have made them the top request type and pulled every average close time toward zero.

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

| total_requests | first_request | last_request |
| --- | --- | --- |
| 884,741 | 2026-01-01 00:14:01 | 2026-12-17 16:14:38 |

**What it means:**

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

### Q10. Are requests closed faster when they're created on weekdays or weekends?
**Result:**

| day_type | closed_requests | avg_days_to_close |
| --- | --- | --- |
| Weekday | 670,500 | 15.0 |
| Weekend | 128,847 | 14.4 |

**What it means:**
