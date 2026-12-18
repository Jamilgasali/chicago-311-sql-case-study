"""
Export the cleaned 311 data from chicago311.db to a CSV that Tableau can open.

Usage: python3 export_for_tableau.py
Creates: tableau/chicago311_requests.csv
(Uses only Python's built-in libraries, so no install is needed.)
"""
import csv
import os
import sqlite3

DB_PATH = "chicago311.db"
OUT_DIR = "tableau"
OUT_FILE = os.path.join(OUT_DIR, "chicago311_requests.csv")

QUERY = """
SELECT r.sr_number,
       r.sr_type,
       r.owner_department,
       r.origin,
       r.status,
       r.created_date,
       r.closed_date,
       r.created_month,
       r.created_weekday,
       r.days_to_close,
       r.community_area AS community_area_number,
       ca.name          AS community_area,
       r.ward
FROM requests r
LEFT JOIN community_areas ca ON r.community_area = ca.community_area
WHERE r.sr_type <> 'Aircraft Noise Complaint'
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    cur = con.execute(QUERY)
    with open(OUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([d[0] for d in cur.description])
        count = 0
        for row in cur:
            writer.writerow(row)
            count += 1
    con.close()
    print(f"Saved {count:,} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()
