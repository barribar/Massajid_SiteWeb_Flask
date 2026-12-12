import sqlite3

conn = sqlite3.connect('massajid.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

all_regions = [dict(r) for r in cursor.execute("SELECT * FROM massajid_app_regions").fetchall()]
all_provinces = [dict(p) for p in cursor.execute("SELECT * FROM massajid_app_provinces").fetchall()]
all_masjids = [dict(m) for m in cursor.execute("SELECT * FROM massajid_app_masjid").fetchall()]

province_map = {p['id']: p for p in all_provinces}
region_map = {r['id']: r for r in all_regions}

print("Sample masjid prefecture_ids:")
for m in all_masjids[:10]:
    prov = province_map.get(m['prefecture_id'])
    reg_id = prov['region_id'] if prov else None
    reg = region_map.get(reg_id)
    print(f"Masjid: {m['nomFr']}, prefecture_id={m['prefecture_id']}, prov={prov['nomFr'] if prov else None}, reg={reg['nomFr'] if reg else None}")

# Check Laayoune region specifically
laayoune_masjids = []
for m in all_masjids:
    prov = province_map.get(m['prefecture_id'])
    reg_id = prov['region_id'] if prov else None
    reg = region_map.get(reg_id)
    if reg and 'Laayoune' in reg['nomFr']:
        laayoune_masjids.append((m['nomFr'], prov['nomFr'], reg['nomFr']))

print(f"\nFound {len(laayoune_masjids)} masjids in Laayoune Sakia El Hamra:")
for name, prov, reg in laayoune_masjids:
    print(f"  - {name} ({prov}, {reg})")
