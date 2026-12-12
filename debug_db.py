import sqlite3
conn = sqlite3.connect('massajid.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Check all provinces and their regions
cursor.execute("SELECT * FROM massajid_app_provinces ORDER BY region_id, id")
provinces = cursor.fetchall()
print(f"Total provinces: {len(provinces)}")
print()

# Group by region
from collections import defaultdict
regions = defaultdict(list)
for p in provinces:
    regions[p['region_id']].append(dict(p))

for region_id in sorted(regions.keys()):
    print(f"Region ID {region_id}:")
    for p in regions[region_id]:
        print(f"  Province {p['id']}: {p['nomFr']}")
    print()

# Now check regions
cursor.execute("SELECT * FROM massajid_app_regions ORDER BY id")
regions_list = cursor.fetchall()
print(f"Total regions: {len(regions_list)}")
for r in regions_list:
    print(f"  Region {r['id']}: {r['nomFr']} ({r['nomAr']})")

# Check specific region - Laayoune
print()
print("=== Checking Laayoune region ===")
cursor.execute("SELECT * FROM massajid_app_regions WHERE nomFr LIKE '%Laayoune%'")
print("Regions named Laayoune:")
for r in cursor.fetchall():
    print(dict(r))

# Find masjids whose region is Laayoune
print()
cursor.execute("""
    SELECT m.*, p.nomFr as province_nomFr
    FROM massajid_app_masjid m
    JOIN massajid_app_provinces p ON m.prefecture_id = p.id
    WHERE p.region_id IN (SELECT id FROM massajid_app_regions WHERE nomFr LIKE '%Laayoune%' OR nomAr LIKE '%العيون%')
""")
print("Masjids in Laayoune region:")
for m in cursor.fetchall():
    print(f"  {m['nomFr']} (province: {m['province_nomFr']})")

print()
# Total count
cursor.execute("""
    SELECT COUNT(*) as total
    FROM massajid_app_masjid m
    JOIN massajid_app_provinces p ON m.prefecture_id = p.id
    WHERE p.region_id IN (SELECT id FROM massajid_app_regions WHERE nomFr LIKE '%Laayoune%' OR nomAr LIKE '%العيون%')
""")
print(f'Total masjids in Laayoune region: {cursor.fetchone()[0]}')