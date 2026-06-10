import sqlite3

def get_db_connection():
    return sqlite3.connect("pokemon_tracker.db")

def setup_collection_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Creates the ledger for your personal collection
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS User_Collection (
            collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_id TEXT UNIQUE,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY(card_id) REFERENCES Cards(id)
        )
    ''')
    conn.commit()
    conn.close()

def search_card():
    search_term = input("\nEnter the name of the Pokémon (e.g., Charizard): ")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # We join the Cards and Sets tables to show you exactly which set the card is from
    cursor.execute('''
        SELECT Cards.id, Cards.name, Sets.name, Cards.number, Cards.rarity
        FROM Cards
        JOIN Sets ON Cards.set_id = Sets.id
        WHERE Cards.name LIKE ?
        LIMIT 10
    ''', ('%' + search_term + '%',))
    
    results = cursor.fetchall()
    conn.close()
    
    if not results:
        print("No cards found.")
        return None
        
    print("\n--- Search Results ---")
    for idx, row in enumerate(results):
        print(f"[{idx}] {row[1]} | Set: {row[2]} | Number: {row[3]} | Rarity: {row[4]} | ID: {row[0]}")
        
    return results

def add_to_collection():
    results = search_card()
    if not results:
        return
        
    try:
        choice = int(input("\nEnter the bracketed number [X] of the card you want to add (or -1 to cancel): "))
        if choice == -1 or choice >= len(results):
            return
            
        selected_card_id = results[choice][0]
        selected_card_name = results[choice][1]
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # INSERT the card. If you already own it, UPDATE the quantity instead.
        cursor.execute('''
            INSERT INTO User_Collection (card_id, quantity)
            VALUES (?, 1)
            ON CONFLICT(card_id) DO UPDATE SET quantity = quantity + 1
        ''', (selected_card_id,))
        
        conn.commit()
        conn.close()
        print(f"\nSuccessfully added {selected_card_name} to your collection!")
        
    except ValueError:
        print("Invalid input.")

def view_collection():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Show everything you own, bringing in names from the Cards and Sets tables
    cursor.execute('''
        SELECT Cards.name, Sets.name, Cards.number, User_Collection.quantity
        FROM User_Collection
        JOIN Cards ON User_Collection.card_id = Cards.id
        JOIN Sets ON Cards.set_id = Sets.id
    ''')
    
    collection = cursor.fetchall()
    conn.close()
    
    print("\n=== My Pokémon Collection ===")
    if not collection:
        print("Your collection is currently empty.")
    else:
        for row in collection:
            print(f"- {row[0]} ({row[1]} #{row[2]}) | Owned: {row[3]}")
    print("=============================\n")

def main_menu():
    setup_collection_table()
    while True:
        print("\n--- Pokémon Tracker ---")
        print("1. Search for a Card & Add to Collection")
        print("2. View My Collection")
        print("3. Exit")
        
        choice = input("Select an option (1-3): ")
        
        if choice == '1':
            add_to_collection()
        elif choice == '2':
            view_collection()
        elif choice == '3':
            print("Exiting Tracker...")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main_menu()
