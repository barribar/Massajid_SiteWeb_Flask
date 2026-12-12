import sqlite3
import json
import sys

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('massajid.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

def get_table_data(table_name):
    rows = cursor.execute(f"SELECT * FROM {table_name} LIMIT 100").fetchall()
    return [dict(r) for r in rows]

data = {
    'regions': get_table_data('massajid_app_regions'),
    'provinces': get_table_data('massajid_app_provinces'),
    'villes': get_table_data('massajid_app_villes'),
    'masjids': get_table_data('massajid_app_masjid'),
    'images': get_table_data('massajid_app_images')
}

with open('db_data.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Data exported to db_data.json")

# Also print schema of masjid table specifically
print("\n--- Masjid Table Schema ---")
schema = cursor.execute("PRAGMA table_info('massajid_app_masjid')").fetchall()
for col in schema:
    print(dict(col))
