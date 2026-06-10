# Pokémon Card Tracker

A fast, offline-first, local web application for tracking your Pokémon TCG collection. It supports standard sets, master sets (Normal vs. Reverse Holo variants), and features a built-in Dark Mode.

## Features
* **Offline Database:** Runs entirely locally using SQLite. No API rate limits or subscriptions.
* **Master Set Tracking:** Track both Normal and Reverse Holo quantities for every card.
* **Visual Dashboards:** Set-level progress tracking and missing-card visual fade effects.
* **Global Search:** Search your entire database and add cards to your collection instantly.

## Prerequisites
* Python 3.8+
* Data dump from the [PokemonTCG/pokemon-tcg-data](https://github.com/PokemonTCG/pokemon-tcg-data) repository.

## Installation & Setup

1. **Clone/Create the Project Folder**
   Ensure all project files (`main.py`, `sync_data.py`, etc.) are in your main directory.

2. **Set up a Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate

3. **Install Dependencies**
   ```bash
   pip install fastapi "unicorn[standard]" jinja2 requests

4. **Ingest the Data**
   Download the sets/en.json and the cards/en/ folder from the Pokemon TCG Github repository to your local folder (It should already be there)

5. **Run the database builders:**
    ```bash
    python3 sync_data.py      # Creates the Sets table
    python3 sync_cards.py     # Creates the Cards table
    python3 migrate_db.py     # Upgrades collection table for Master Sets
    ```

6. **Running the application**
    Start the local FastAPI server:
    ```bash
    uvicorn main:app reload
    ```
Open your web browser and navigate to http://127.0.0.1:8000.



