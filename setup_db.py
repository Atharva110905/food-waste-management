"""
setup_db.py — Run this ONCE to create the SQLite database from CSV files.
Usage: python setup_db.py
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "food_waste.db"

def setup():
    # Detect CSV folder (same dir as this script)
    base = os.path.dirname(os.path.abspath(__file__))

    print("📦 Loading CSV files...")
    providers  = pd.read_csv(os.path.join(base, "providers_data.csv"))
    receivers  = pd.read_csv(os.path.join(base, "receivers_data.csv"))
    food       = pd.read_csv(os.path.join(base, "food_listings_data.csv"))
    claims     = pd.read_csv(os.path.join(base, "claims_data.csv"))

    # Normalise column names
    providers.columns  = [c.strip() for c in providers.columns]
    receivers.columns  = [c.strip() for c in receivers.columns]
    food.columns       = [c.strip() for c in food.columns]
    claims.columns     = [c.strip() for c in claims.columns]

    conn = sqlite3.connect(os.path.join(base, DB_PATH))
    cur  = conn.cursor()

    print("🗄️  Creating tables...")
    cur.executescript("""
        DROP TABLE IF EXISTS claims;
        DROP TABLE IF EXISTS food_listings;
        DROP TABLE IF EXISTS providers;
        DROP TABLE IF EXISTS receivers;

        CREATE TABLE providers (
            Provider_ID   INTEGER PRIMARY KEY,
            Name          TEXT,
            Type          TEXT,
            Address       TEXT,
            City          TEXT,
            Contact       TEXT
        );

        CREATE TABLE receivers (
            Receiver_ID  INTEGER PRIMARY KEY,
            Name         TEXT,
            Type         TEXT,
            City         TEXT,
            Contact      TEXT
        );

        CREATE TABLE food_listings (
            Food_ID       INTEGER PRIMARY KEY,
            Food_Name     TEXT,
            Quantity      INTEGER,
            Expiry_Date   TEXT,
            Provider_ID   INTEGER,
            Provider_Type TEXT,
            Location      TEXT,
            Food_Type     TEXT,
            Meal_Type     TEXT,
            FOREIGN KEY (Provider_ID) REFERENCES providers(Provider_ID)
        );

        CREATE TABLE claims (
            Claim_ID    INTEGER PRIMARY KEY,
            Food_ID     INTEGER,
            Receiver_ID INTEGER,
            Status      TEXT,
            Timestamp   TEXT,
            FOREIGN KEY (Food_ID)     REFERENCES food_listings(Food_ID),
            FOREIGN KEY (Receiver_ID) REFERENCES receivers(Receiver_ID)
        );
    """)

    print("📥 Inserting data...")
    providers.to_sql("providers",    conn, if_exists="append", index=False)
    receivers.to_sql("receivers",    conn, if_exists="append", index=False)
    food.to_sql("food_listings",     conn, if_exists="append", index=False)
    claims.to_sql("claims",          conn, if_exists="append", index=False)

    conn.commit()
    conn.close()
    print(f"✅ Database ready → {DB_PATH}")

if __name__ == "__main__":
    setup()
