import sqlite3
import json

conn = sqlite3.connect('massajid.db')
cursor = conn.cursor()

tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
print('Tables:', tables)

for t in tables:
    table_name = t[0]
    print(f'\n--- Table: {table_name} ---')
    schema = cursor.execute(f"PRAGMA table_info('{table_name}')").fetchall()
    for col in schema:
        print(col)
    count = cursor.execute(f"SELECT COUNT(*) FROM '{table_name}';").fetchone()[0]
    print(f'Total rows: {count}')
    sample = cursor.execute(f"SELECT * FROM '{table_name}' LIMIT 3;").fetchall()
    print('Sample rows:', sample)
