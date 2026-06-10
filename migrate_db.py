import sqlite3

def migrate():
    print("Connecting to database...")
    conn = sqlite3.connect("pokemon_tracker.db")
    cursor = conn.cursor()
    
    # 1. Rename the old table so we don't lose your current collection
    print("Backing up current collection...")
    cursor.execute("ALTER TABLE User_Collection RENAME TO Old_User_Collection")
    
    # 2. Create the new, upgraded table
    print("Creating upgraded Master Set table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS User_Collection (
            collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_id TEXT UNIQUE,
            normal_qty INTEGER DEFAULT 0,
            reverse_qty INTEGER DEFAULT 0,
            FOREIGN KEY(card_id) REFERENCES Cards(id)
        )
    ''')
    
    # 3. Move your old data into the new table (defaulting your current cards to 'normal_qty')
    print("Transferring cards to new system...")
    cursor.execute('''
        INSERT INTO User_Collection (card_id, normal_qty, reverse_qty)
        SELECT card_id, quantity, 0 FROM Old_User_Collection
    ''')
    
    # 4. Clean up the old table
    cursor.execute("DROP TABLE Old_User_Collection")
    
    conn.commit()
    conn.close()
    print("Migration complete! Your database now supports Variants.")

if __name__ == "__main__":
    migrate()
