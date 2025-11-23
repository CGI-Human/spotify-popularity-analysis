# 02_prepare_and_eda.py
# Run from: C:\Users\prashant\Desktop\project\notebooks\
# Output files go to: ..\data\spotify_clean.csv and ..\outputs\*.png

import os
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ---------- Paths ----------
ROOT = Path("..")  # one level up from notebooks/
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
RAW = DATA_DIR / "dataset.csv"
CLEAN = DATA_DIR / "spotify_clean.csv"

# Make sure folders exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------- Load ----------
if not RAW.exists():
    raise FileNotFoundError(f"Can't find {RAW}. Put your dataset.csv in {DATA_DIR}")

df = pd.read_csv(RAW)
print("Loaded:", RAW.resolve())
print("Shape:", df.shape)

# ---------- Minimal clean ----------
# Drop junk column if present
df = df.drop(columns=["Unnamed: 0"], errors="ignore")

# Keep essential columns if they exist
essential = [
    "track_id","track_name","artists","album_name","track_genre",
    "popularity","duration_ms","explicit","danceability","energy",
    "loudness","speechiness","acousticness","instrumentalness",
    "liveness","valence","tempo","key","mode","time_signature"
]
present = [c for c in essential if c in df.columns]
df = df.dropna(subset=["track_id","track_name","artists","popularity","duration_ms","danceability","energy","loudness","valence","tempo","track_genre"], how="any")
df = df.drop_duplicates(subset=["track_id"])

# Simple features
df["duration_min"] = df["duration_ms"] / 60000.0
if "explicit" in df.columns:
    df["is_explicit"] = df["explicit"].astype(int)

# Reasonable bounds
df = df[(df["popularity"].between(0, 100)) & (df["duration_min"].between(0.5, 12))]

# Save cleaned
df.to_csv(CLEAN, index=False)
print("Saved cleaned CSV:", CLEAN.resolve())
print("Clean shape:", df.shape)

# ---------- EDA ----------
plt.rcParams["figure.figsize"] = (9, 5)

num_cols = [c for c in [
    "popularity","duration_min","danceability","energy","valence",
    "loudness","tempo","speechiness","acousticness","instrumentalness","liveness"
] if c in df.columns]

print("\nDescribe (key numeric cols):")
print(df[num_cols].describe())

corr = df[num_cols].corr().round(2)
print("\nCorrelation with popularity:")
print(corr["popularity"].sort_values(ascending=False))

# Plots
(df["popularity"].plot(kind="hist", bins=30, edgecolor="black"))
plt.title("Popularity distribution")
plt.xlabel("Popularity"); plt.ylabel("Count"); plt.tight_layout()
plt.savefig(OUT_DIR / "popularity_hist.png"); plt.clf()

sample = df.sample(n=min(15000, len(df)), random_state=42)
if {"danceability","energy"}.issubset(sample.columns):
    plt.scatter(sample["danceability"], sample["energy"], alpha=0.3, s=8)
    plt.title("Danceability vs Energy")
    plt.xlabel("Danceability"); plt.ylabel("Energy"); plt.tight_layout()
    plt.savefig(OUT_DIR / "dance_vs_energy.png"); plt.clf()

if {"duration_min","popularity"}.issubset(sample.columns):
    plt.scatter(sample["duration_min"], sample["popularity"], alpha=0.3, s=8)
    plt.title("Duration vs Popularity")
    plt.xlabel("Duration (min)"); plt.ylabel("Popularity"); plt.tight_layout()
    plt.savefig(OUT_DIR / "duration_vs_popularity.png"); plt.clf()

print("Plots saved to:", OUT_DIR.resolve())
print("\nDONE.")
