import sqlite3
import json
import os
import glob

def setup_database():
    print("Connecting to local database...")
    conn = sqlite3.connect("pokemon_tracker.db")
    cursor = conn.cursor()
    
    # Create the Cards table. We link it to the Sets table using a Foreign Key
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Cards (
            id TEXT PRIMARY KEY,
            name TEXT,
            supertype TEXT,
            set_id TEXT,
            number TEXT,
            rarity TEXT,
            image_url TEXT,
            FOREIGN KEY(set_id) REFERENCES Sets(id)
        )
    ''')
    conn.commit()
    return conn

def sync_cards_local(conn):
    # This path points to the unzipped folder you just downloaded
    cards_dir = "pokemon-tcg-data-master/pokemon-tcg-data-master/cards/en"
    
    if not os.path.exists(cards_dir):
        print(f"Error: Could not find '{cards_dir}'. Make sure you extracted the ZIP into this folder.")
        return

    cursor = conn.cursor()
    
    # Find all .json files in that directory
    json_files = glob.glob(os.path.join(cards_dir, "*.json"))
    print(f"Found {len(json_files)} set files. Processing cards... this might take a few seconds.")
    
    total_cards_added = 0
    
    # Loop through each set's JSON file
    for file_path in json_files:
        # The filename itself (e.g., 'base1.json') is our set_id ('base1')
        set_id = os.path.basename(file_path).replace('.json', '')
        
        with open(file_path, 'r', encoding='utf-8') as f:
            cards_data = json.load(f)
            
        for card in cards_data:
            # The data structure nests images, so we safely extract the small image URL
            images = card.get('images', {})
            image_url = images.get('small', '')
            
            cursor.execute('''
                INSERT OR IGNORE INTO Cards (id, name, supertype, set_id, number, rarity, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                card.get('id'), 
                card.get('name'), 
                card.get('supertype'), 
                set_id, 
                card.get('number'), 
                card.get('rarity'), 
                image_url
            ))
            
            if cursor.rowcount > 0:
                total_cards_added += 1

    conn.commit()
    print(f"Sync complete. Added {total_cards_added} new cards to the database.")

if __name__ == "__main__":
    db_conn = setup_database()
    sync_cards_local(db_conn)
    db_conn.close()

