from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import sqlite3

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def get_db_connection():
    conn = sqlite3.connect("pokemon_tracker.db")
    conn.row_factory = sqlite3.Row 
    return conn

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # FIX: We now SUM the normal_qty and reverse_qty to get total raw cards
    cursor.execute('''
        SELECT Sets.id, Sets.name, Sets.releaseDate, Sets.total, 
               COUNT(DISTINCT User_Collection.card_id) as unique_owned,
               SUM(User_Collection.normal_qty + User_Collection.reverse_qty) as total_owned
        FROM Sets
        JOIN Cards ON Sets.id = Cards.set_id
        JOIN User_Collection ON Cards.id = User_Collection.card_id
        GROUP BY Sets.id
        ORDER BY Sets.releaseDate DESC
    ''')
    owned_sets = cursor.fetchall()
    conn.close()
    
    return templates.TemplateResponse(
        request=request, name="index.html", context={"sets": owned_sets}
    )

@app.get("/search", response_class=HTMLResponse)
async def search_cards(request: Request, q: str = ""):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # FIX: We now pull normal_qty and reverse_qty separately
    cursor.execute('''
        SELECT Cards.*, Sets.name as set_name, 
               IFNULL(User_Collection.normal_qty, 0) as normal_qty,
               IFNULL(User_Collection.reverse_qty, 0) as reverse_qty
        FROM Cards
        JOIN Sets ON Cards.set_id = Sets.id
        LEFT JOIN User_Collection ON Cards.id = User_Collection.card_id
        WHERE Cards.name LIKE ?
        ORDER BY Sets.releaseDate DESC
    ''', ('%' + q + '%',))
    
    results = cursor.fetchall()
    conn.close()
    
    return templates.TemplateResponse(
        request=request, name="search.html", context={"results": results, "query": q}
    )


# NEW: The Set Detail Route
@app.get("/set/{set_id}", response_class=HTMLResponse)
async def view_set(request: Request, set_id: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Get the Set Information
    cursor.execute("SELECT * FROM Sets WHERE id = ?", (set_id,))
    set_info = cursor.fetchone()
    
    # 2. Get all cards in this specific set, and see if the user owns them
    # CAST(number AS INTEGER) ensures card 10 comes after card 9, not card 1.
    cursor.execute('''
        SELECT Cards.*, 
               IFNULL(User_Collection.normal_qty, 0) as normal_qty,
               IFNULL(User_Collection.reverse_qty, 0) as reverse_qty
        FROM Cards
        LEFT JOIN User_Collection ON Cards.id = User_Collection.card_id
        WHERE Cards.set_id = ?
        ORDER BY CAST(Cards.number AS INTEGER), Cards.number
    ''', (set_id,))

    cards = cursor.fetchall()
    conn.close()
    
    return templates.TemplateResponse(
        request=request, name="set.html", context={"set": set_info, "cards": cards}
    )

# Updated Add Route that handles variants
@app.get("/add/{card_id}/{variant}")
async def add_card(request: Request, card_id: str, variant: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if variant == "reverse":
        cursor.execute('''
            INSERT INTO User_Collection (card_id, normal_qty, reverse_qty)
            VALUES (?, 0, 1)
            ON CONFLICT(card_id) DO UPDATE SET reverse_qty = reverse_qty + 1
        ''', (card_id,))
    else:
        cursor.execute('''
            INSERT INTO User_Collection (card_id, normal_qty, reverse_qty)
            VALUES (?, 1, 0)
            ON CONFLICT(card_id) DO UPDATE SET normal_qty = normal_qty + 1
        ''', (card_id,))
    
    conn.commit()
    conn.close()
    return RedirectResponse(url=request.headers.get("referer", "/"), status_code=302)

@app.get("/remove/{card_id}/{variant}")
async def remove_card(request: Request, card_id: str, variant: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if variant == "reverse":
        cursor.execute('''
            UPDATE User_Collection 
            SET reverse_qty = MAX(0, reverse_qty - 1) 
            WHERE card_id = ?
        ''', (card_id,))
    else:
        cursor.execute('''
            UPDATE User_Collection 
            SET normal_qty = MAX(0, normal_qty - 1) 
            WHERE card_id = ?
        ''', (card_id,))
    
    conn.commit()
    conn.close()
    return RedirectResponse(url=request.headers.get("referer", "/"), status_code=302)


