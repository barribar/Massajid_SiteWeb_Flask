import json, sqlite3
from collections import Counter

with open("db_data.json", encoding="utf-8") as f:
    d = json.load(f)

regions = {r["id"]: r["nomFr"] for r in d["regions"]}
provinces = {p["id"]: p for p in d["provinces"]}

print("=== JSON export (db_data.json) ===")
for rid in sorted(regions):
    provs = [p for p in d["provinces"] if p["region_id"] == rid]
    counts = Counter()
    for m in d["masjids"]:
        p = provinces.get(m["prefecture_id"])
        if p and p["region_id"] == rid:
            counts[m["prefecture_id"]] += 1
    total = sum(counts.values())
    print(f"Region {rid:2d} {regions[rid]:35s} provs={[p['nomFr'] for p in provs]} masjid_ids={dict(counts)} total={total}")

print("\n=== Detail region 11 (Laayoune) in JSON ===")
laay_provs = [p for p in d["provinces"] if p["region_id"] == 11]
print("Provinces region 11:", [(p["id"], p["nomFr"]) for p in laay_provs])
for m in d["masjids"]:
    p = provinces.get(m["prefecture_id"])
    if p and p["region_id"] == 11:
        print(" ", m["id"], m["nomFr"], "| prefecture_id=", m["prefecture_id"], p["nomFr"])

print("\n=== SQLite massajid.db (source de generate_website.py) ===")
conn = sqlite3.connect("massajid.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()
try:
    rows = cur.execute("""
        SELECT r.id AS rid, r.nomFr AS rname, p.id AS pid, p.nomFr AS pname, COUNT(m.id) AS n
        FROM massajid_app_regions r
        LEFT JOIN massajid_app_provinces p ON p.region_id = r.id
        LEFT JOIN massajid_app_masjid m ON m.prefecture_id = p.id
        GROUP BY r.id, p.id ORDER BY r.id, p.id
    """).fetchall()
    for row in rows:
        print(dict(row))
    print("\nMasjids rattachees a region 11 dans SQLite:")
    for row in cur.execute("""
        SELECT m.id, m.nomFr, m.prefecture_id, p.nomFr AS pname, p.region_id
        FROM massajid_app_masjid m JOIN massajid_app_provinces p ON m.prefecture_id=p.id
        WHERE p.region_id=11
    """):
        print(" ", dict(row))
    print("Total masjids SQLite:", cur.execute("SELECT COUNT(*) FROM massajid_app_masjid").fetchone()[0])
    print("Prefecture_ids distincts SQLite:", [r[0] for r in cur.execute("SELECT DISTINCT prefecture_id FROM massajid_app_masjid ORDER BY prefecture_id")])
except Exception as e:
    print("ERREUR SQLite:", e)
finally:
    conn.close()
