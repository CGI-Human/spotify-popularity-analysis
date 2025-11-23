# 04_load_mysql_interactive.py
# Requires: pip install pandas sqlalchemy mysql-connector-python

import sys
from pathlib import Path
import pandas as pd
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from sqlalchemy.types import Integer, Float, String, Boolean
from sqlalchemy.exc import OperationalError

def ask(prompt, default=None):
    s = input(f"{prompt}{' ['+default+']' if default else ''}: ").strip()
    return s or default

def main():
    host = ask("MySQL host", "localhost")
    port = ask("MySQL port", "3306")
    user = ask("MySQL user (e.g., root or spotify_user)", "root")
    pwd  = input("MySQL password (visible): ").strip()   # visible instead of getpass
    db   = ask("Database to use/create", "spotify")
    csv_path = ask("Path to CSV", "../data/spotify_clean.csv")

    csv = Path(csv_path)
    if not csv.exists():
        print(f"ERROR: CSV not found at {csv.resolve()}"); sys.exit(1)

    pwd_enc = quote_plus(pwd)
    server_url = f"mysql+mysqlconnector://{user}:{pwd_enc}@{host}:{port}/"
    db_url     = f"mysql+mysqlconnector://{user}:{pwd_enc}@{host}:{port}/{db}"

    print("\nConnecting to MySQL server…")
    try:
        server_engine = create_engine(server_url, pool_recycle=3600)
        with server_engine.begin() as con:
            con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db}`;"))
        print(f"OK: Database `{db}` is ready.")
    except OperationalError as e:
        print("\nAUTH/CONNECTION ERROR reaching server.")
        print("Check service running + host/port/user/password.")
        print(f"Details: {e.orig}"); sys.exit(2)

    print(f"\nConnecting to `{db}` and loading CSV…")
    try:
        engine = create_engine(db_url, pool_recycle=3600)
        df = pd.read_csv(csv)

        # Trim text columns
        for col, width in {"artists":255,"album_name":255,"track_name":255,"track_genre":100}.items():
            if col in df.columns: df[col] = df[col].astype(str).str.slice(0, width)

        dtypes = {
            "track_id": String(50), "track_name": String(255), "artists": String(255),
            "album_name": String(255), "track_genre": String(100),
            "popularity": Integer(), "duration_ms": Integer(), "duration_min": Float(),
            "explicit": Boolean(), "is_explicit": Integer(),
            "danceability": Float(), "energy": Float(), "loudness": Float(),
            "speechiness": Float(), "acousticness": Float(), "instrumentalness": Float(),
            "liveness": Float(), "valence": Float(), "tempo": Float(),
            "key": Integer(), "mode": Integer(), "time_signature": Integer(),
        }
        cols_order = [c for c in dtypes if c in df.columns]
        if cols_order: df = df[cols_order]

        with engine.begin() as con:
            df.to_sql("spotify", con, if_exists="replace", index=False, dtype=dtypes)
            con.execute(text("CREATE INDEX IF NOT EXISTS idx_spotify_genre   ON spotify(track_genre);"))
            con.execute(text("CREATE INDEX IF NOT EXISTS idx_spotify_artists ON spotify(artists);"))
            con.execute(text("CREATE INDEX IF NOT EXISTS idx_spotify_pop     ON spotify(popularity);"))

        print(f"\nSUCCESS: Loaded table `spotify` into `{db}`. Rows: {len(df)}")

    except OperationalError as e:
        print("\nAUTH/WRITE ERROR. Likely bad creds or no privileges on DB.")
        print(f"Details: {e.orig}"); sys.exit(3)

if __name__ == "__main__":
    main()

