# 04_load_mysql_interactive.py
# Run from: C:\Users\prashant\Desktop\project\notebooks\
# CSV path to enter when prompted: ../data/spotify_clean.csv

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.types import Integer, Float, String, Boolean

def main():
    print("=== MySQL CSV Loader (SQLAlchemy types) ===")

    host = input("MySQL host [localhost]: ") or "localhost"
    port = input("MySQL port [3306]: ") or "3306"
    user = input("MySQL user (e.g., root or spotify_user) [root]: ") or "root"
    password = input("MySQL password (visible): ") or ""
    db = input("Database to use/create [spotify]: ") or "spotify"
    csv_path = input("Path to CSV [../data/spotify_clean.csv]: ") or "../data/spotify_clean.csv"

    print("\nConnecting to MySQL server…")
    # Use mysql-connector driver (more forgiving with auth)
    server_engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}")
    with server_engine.begin() as con:
        con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db}`"))
        print(f"OK: Database `{db}` is ready.")

    engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{db}")
    print(f"\nConnecting to `{db}` and loading CSV…")

    df = pd.read_csv(csv_path)

    # Trim long text columns so MySQL VARCHARs don’t choke
    for col, width in {
        "artists": 255,
        "album_name": 255,
        "track_name": 255,
        "track_genre": 100,
    }.items():
        if col in df.columns:
            df[col] = df[col].astype(str).str.slice(0, width)

    # SQLAlchemy dtypes (this is the important fix)
    dtypes = {
        "track_id": String(50),
        "track_name": String(255),
        "artists": String(255),
        "album_name": String(255),
        "track_genre": String(100),
        "popularity": Integer(),
        "duration_ms": Integer(),
        "duration_min": Float(),
        "explicit": Boolean(),
        "is_explicit": Integer(),
        "danceability": Float(),
        "energy": Float(),
        "loudness": Float(),
        "speechiness": Float(),
        "acousticness": Float(),
        "instrumentalness": Float(),
        "liveness": Float(),
        "valence": Float(),
        "tempo": Float(),
        "key": Integer(),
        "mode": Integer(),
        "time_signature": Integer(),
    }

    # Keep only columns we have a dtype for (and in a stable order)
    cols_order = [c for c in dtypes.keys() if c in df.columns]
    if cols_order:
        df = df[cols_order]

    with engine.begin() as con:
        df.to_sql("spotify", con, if_exists="replace", index=False, dtype=dtypes)

        # Safe index creation (older MySQL lacks IF NOT EXISTS)
        def safe_create(sql):
            try:
                con.execute(text(sql))
            except Exception as e:
                msg = str(e).lower()
                if "exists" in msg or "duplicate" in msg:
                    pass
                else:
                    raise

        safe_create("CREATE INDEX idx_spotify_genre   ON spotify (track_genre)")
        safe_create("CREATE INDEX idx_spotify_artists ON spotify (artists)")
        safe_create("CREATE INDEX idx_spotify_pop     ON spotify (popularity)")

    print(f"\nSUCCESS: Loaded table `spotify` into `{db}`. Rows: {len(df)}")

if __name__ == "__main__":
    main()
