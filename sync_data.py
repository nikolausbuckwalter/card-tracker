import sqlite3
import json
import os

def setup_database():
    print("Connecting to local database...")
    conn = sqlite3.connect("pokemon_tracker.db")
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Sets (
            id TEXT PRIMARY KEY,
            name TEXT,
            series TEXT,
            printedTotal INTEGER,
            total INTEGER,
            releaseDate TEXT
        )
    ''')
    conn.commit()
    return conn

def sync_sets_local(conn):
    file_path = "en.json"
    
    # Check if the file exists in the directory
    if not os.path.exists(file_path):
        print(f"Error: Could not find '{file_path}'. Please ensure it is saved in the same folder as this script.")
        return

    print(f"Reading local data from {file_path}...")
    
    # Open and read the local JSON file
    with open(file_path, 'r', encoding='utf-8') as file:
        sets_data = json.load(file)
        
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM Sets")
    local_count = cursor.fetchone()[0]
    print(f"Currently have {local_count} sets in the local database.")

    new_sets_added = 0
    
    for s in sets_data:
        cursor.execute('''
            INSERT OR IGNORE INTO Sets (id, name, series, printedTotal, total, releaseDate)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (s.get('id'), s.get('name'), s.get('series'), s.get('printedTotal'), s.get('total'), s.get('releaseDate')))
        
        if cursor.rowcount > 0:
            print(f"New Set Added: {s.get('name')} ({s.get('releaseDate')})")
            new_sets_added += 1

    conn.commit()
    print(f"Sync complete. Added {new_sets_added} new sets.")

if __name__ == "__main__":
    db_conn = setup_database()
    sync_sets_local(db_conn)
    db_conn.close()

