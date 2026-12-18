"""
Chicago 311 pipeline: download service requests from the Chicago Data Portal,
clean them, and load them into a SQLite database (chicago311.db).

Usage:
    python3 pipeline.py             # last 12 months of real data (downloads one month at a time)
    python3 pipeline.py --months 6  # smaller download
    python3 pipeline.py --sample    # fake data, for testing without internet
"""
import argparse
import random
import sqlite3
import time
from datetime import datetime, timedelta

import pandas as pd
import requests

API_URL = "https://data.cityofchicago.org/resource/v6vf-nfxy.json"
DB_PATH = "chicago311.db"
PAGE_SIZE = 25000

# Not service work: info-only calls, and aircraft noise complaints, which are
# logged automatically in huge numbers (about a third of all requests) and
# closed the same day, so they would distort every count and average.
EXCLUDED_TYPES = {"311 INFORMATION ONLY CALL", "Aircraft Noise Complaint"}
COLUMNS = ["sr_number", "sr_type", "owner_department", "origin", "status",
           "created_date", "closed_date", "community_area", "ward", "duplicate"]

COMMUNITY_AREAS = [
    "Rogers Park", "West Ridge", "Uptown", "Lincoln Square", "North Center", "Lake View",
    "Lincoln Park", "Near North Side", "Edison Park", "Norwood Park", "Jefferson Park",
    "Forest Glen", "North Park", "Albany Park", "Portage Park", "Irving Park", "Dunning",
    "Montclare", "Belmont Cragin", "Hermosa", "Avondale", "Logan Square", "Humboldt Park",
    "West Town", "Austin", "West Garfield Park", "East Garfield Park", "Near West Side",
    "North Lawndale", "South Lawndale", "Lower West Side", "Loop", "Near South Side",
    "Armour Square", "Douglas", "Oakland", "Fuller Park", "Grand Boulevard", "Kenwood",
    "Washington Park", "Hyde Park", "Woodlawn", "South Shore", "Chatham", "Avalon Park",
    "South Chicago", "Burnside", "Calumet Heights", "Roseland", "Pullman", "South Deering",
    "East Side", "West Pullman", "Riverdale", "Hegewisch", "Garfield Ridge", "Archer Heights",
    "Brighton Park", "McKinley Park", "Bridgeport", "New City", "West Elsdon", "Gage Park",
    "Clearing", "West Lawn", "Chicago Lawn", "West Englewood", "Englewood",
    "Greater Grand Crossing", "Ashburn", "Auburn Gresham", "Beverly", "Washington Heights",
    "Mount Greenwood", "Morgan Park", "O'Hare", "Edgewater",
]


def fetch_page(params):
    """One API request, with retries for slow responses."""
    for attempt in range(4):
        try:
            resp = requests.get(API_URL, params=params, timeout=300)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as err:
            if attempt == 3:
                raise
            wait = 10 * (attempt + 1)
            print(f"  Request failed ({err.__class__.__name__}), retrying in {wait}s...", flush=True)
            time.sleep(wait)


def extract(months):
    """Download requests one month at a time (small requests are much faster)."""
    today = datetime.now()
    start = (today.replace(day=1) - timedelta(days=30 * (months - 1))).replace(day=1)
    rows = []
    month_start = start
    while month_start <= today:
        next_month = (month_start + timedelta(days=32)).replace(day=1)
        where = (f"created_date >= '{month_start:%Y-%m-%dT00:00:00}' "
                 f"AND created_date < '{next_month:%Y-%m-%dT00:00:00}'")
        offset, month_rows = 0, 0
        while True:
            params = {"$select": ",".join(COLUMNS), "$where": where,
                      "$order": ":id", "$limit": PAGE_SIZE, "$offset": offset}
            print(f"  Requesting {month_start:%Y-%m} rows {offset:,}-{offset + PAGE_SIZE:,}...", flush=True)
            page = fetch_page(params)
            kept = [r for r in page if r.get("sr_type") not in EXCLUDED_TYPES]
            rows.extend(kept)
            month_rows += len(kept)
            if len(page) < PAGE_SIZE:
                break
            offset += PAGE_SIZE
        print(f"  {month_start:%Y-%m}: {month_rows:,} requests (total {len(rows):,})", flush=True)
        month_start = next_month
    return pd.DataFrame(rows)


def make_sample(n=5000):
    """Fake data with the same columns, for testing the pipeline offline."""
    types = ["Pothole in Street Complaint", "Graffiti Removal Request", "Street Light Out Complaint",
             "Rodent Baiting/Rat Complaint", "Abandoned Vehicle Complaint", "Garbage Cart Maintenance"]
    rows, start = [], datetime.now() - timedelta(days=365)
    for i in range(n):
        created = start + timedelta(minutes=random.randint(0, 365 * 24 * 60))
        status = random.choices(["Completed", "Open", "Canceled"], [0.8, 0.15, 0.05])[0]
        closed = created + timedelta(hours=random.randint(1, 24 * 60)) if status == "Completed" else None
        rows.append({
            "sr_number": f"SR{i:08d}", "sr_type": random.choice(types),
            "owner_department": "Streets and Sanitation", "origin": random.choice(["Phone Call", "Internet", "Mobile Device"]),
            "status": status, "created_date": created.isoformat(),
            "closed_date": closed.isoformat() if closed else None,
            "community_area": str(random.randint(1, 77)), "ward": str(random.randint(1, 50)),
            "duplicate": random.random() < 0.05,
        })
    return pd.DataFrame(rows)


def transform(df):
    missing = [c for c in ["sr_number", "sr_type", "status", "created_date"] if c not in df.columns]
    if missing:
        raise SystemExit(f"Missing columns from the API: {missing}. Send this message to Claude.")
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    df = df[COLUMNS].drop_duplicates(subset="sr_number")

    # Remove requests the city marked as duplicates of an earlier request
    df["duplicate"] = df["duplicate"].astype(str).str.lower().eq("true").astype(int)
    df = df[df["duplicate"] == 0].drop(columns="duplicate")

    created = pd.to_datetime(df["created_date"], errors="coerce")
    closed = pd.to_datetime(df["closed_date"], errors="coerce")
    df = df[created.notna()].copy()
    created, closed = created[df.index], closed[df.index]

    df["created_date"] = created.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["closed_date"] = closed.dt.strftime("%Y-%m-%d %H:%M:%S")
    df["created_month"] = created.dt.strftime("%Y-%m")
    df["created_weekday"] = created.dt.day_name()
    days = (closed - created).dt.total_seconds() / 86400
    df["days_to_close"] = days.where(days >= 0).round(2)
    df["community_area"] = pd.to_numeric(df["community_area"], errors="coerce").astype("Int64")
    df["ward"] = pd.to_numeric(df["ward"], errors="coerce").astype("Int64")
    return df


def load(df):
    con = sqlite3.connect(DB_PATH)
    df.to_sql("requests", con, if_exists="replace", index=False)
    areas = pd.DataFrame({"community_area": range(1, 78), "name": COMMUNITY_AREAS})
    areas.to_sql("community_areas", con, if_exists="replace", index=False)
    con.execute("CREATE INDEX IF NOT EXISTS idx_type ON requests(sr_type)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_area ON requests(community_area)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_month ON requests(created_month)")
    con.commit()
    con.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", type=int, default=12)
    parser.add_argument("--sample", action="store_true")
    args = parser.parse_args()

    print("Extracting...", flush=True)
    raw = make_sample() if args.sample else extract(args.months)
    print("Transforming...")
    df = transform(raw)
    print("Loading...")
    load(df)
    print(f"Done: {len(df):,} requests saved to {DB_PATH}")


if __name__ == "__main__":
    main()
