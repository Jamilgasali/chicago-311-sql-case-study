"""
Run every query in queries.sql against chicago311.db and write the results
into README.md under each question's "Result" heading.

Usage: python3 run_queries.py
"""
import re
import sqlite3

DB_PATH = "chicago311.db"


def to_markdown(columns, rows):
    def fmt(v):
        if v is None:
            return ""
        if isinstance(v, float):
            return f"{v:,.1f}"
        if isinstance(v, int):
            return f"{v:,}"
        return str(v)
    lines = ["| " + " | ".join(columns) + " |",
             "| " + " | ".join("---" for _ in columns) + " |"]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def main():
    sql = open("queries.sql").read()
    blocks = re.split(r"^-- Q(\d+)\..*$", sql, flags=re.M)
    con = sqlite3.connect(DB_PATH)
    readme = open("README.md").read()

    for i in range(1, len(blocks), 2):
        num, body = blocks[i], blocks[i + 1]
        query = "\n".join(l for l in body.splitlines() if not l.strip().startswith("--")).strip()
        cur = con.execute(query)
        table = to_markdown([d[0] for d in cur.description], cur.fetchall())
        pattern = rf"(### Q{num}\..*?\n\*\*Result:\*\*\n).*?(\n\*\*What it means:\*\*)"
        readme = re.sub(pattern, lambda m: m.group(1) + "\n" + table + "\n" + m.group(2),
                        readme, count=1, flags=re.S)
        print(f"Q{num}: done")

    open("README.md", "w").write(readme)
    con.close()
    print("README.md updated with all results.")


if __name__ == "__main__":
    main()
