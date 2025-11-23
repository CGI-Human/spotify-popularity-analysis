# Spotify Song Popularity – Python & Power BI

This project explores what makes a Spotify track popular using a dataset of ~114k songs.  
I used Python for cleaning and feature engineering, then built an interactive dashboard in Power BI to analyse trends across genre, explicit content, tempo and song length.

---

## 1. Objective

Answer a simple question:

> What patterns in audio features and metadata are associated with higher track popularity on Spotify?

The goal is not to build a perfect predictive model, but to show an end-to-end workflow:  
**raw CSV → cleaned dataset → (optional) SQL → Power BI dashboard.**

---

## 2. Data

- Source: Spotify tracks dataset (public, third-party)  
  - Columns include: `track_id`, `track_name`, `artists`, `track_genre`, `popularity`,  
    `duration_ms`, `explicit`, `danceability`, `energy`, `tempo`, `valence`, etc.
- Size: ~114,000 rows, 20+ columns

Files used:

- `data/dataset.csv` – original dataset
- `data/spotify_clean.csv` – cleaned / filtered version used in the dashboard

---

## 3. Tech stack

- **Python**: pandas, matplotlib
- **SQL (MySQL)**: for practice loading tabular data into a relational database
- **Power BI**: final visualisation and exploration

---

## 4. Workflow

### 4.1. Data preparation (Python)

Main scripts (in `notebooks/`):

- `01_load_data.py`  
  - Loads the raw CSV  
  - Basic inspection (shape, dtypes, null counts)

- `02_prepare_and_eda.py`  
  - Drops duplicate tracks  
  - Removes invalid durations (e.g. 0 ms)  
  - Converts `duration_ms` → `duration_min`  
  - Creates bins for:
    - **TempoRange** (Slow / Medium / Fast)  
    - **DurationBinMin** (0–1, 1–2, … minutes)  
  - Saves the cleaned dataset to `data/spotify_clean.csv`  
  - Simple EDA: summary stats and correlations vs. popularity

### 4.2. (Optional) Load into MySQL

- `04_load_mysql_interactive.py`  
  - Prompts for MySQL connection details  
  - Creates a database (e.g. `spotify`) if it doesn’t exist  
  - Loads `spotify_clean.csv` into a `spotify` table

This step is mainly to practice working with SQL databases.

### 4.3. Visualisation (Power BI)

Report file:

- `powerbi/spotify_dashboard.pbix`

Key measures:

- `Avg Popularity = AVERAGE('spotify_clean'[popularity])`
- `Songs = COUNTROWS('spotify_clean')`

Main visuals on the report page:

1. **Average popularity by track_genre (top 15)**  
2. **Average popularity by explicit flag** (explicit vs clean)  
3. **Average popularity by tempo bucket** (Slow / Medium / Fast)  
4. **Average popularity by duration (minutes)** using duration bins  
5. **Top artists by average popularity (min 20 tracks)**  
   - X-axis: `Avg Popularity`  
   - Y-axis: `artists`  
   - Filter: `Songs >= 20`

Screenshot of the report:

![Spotify popularity dashboard](assets/spotify_dashboard.png)

---

## 5. Example insights

Some example findings from the dashboard:

- Popularity varies more by **artist** and **genre** than by individual audio features.
- **Explicit** tracks are slightly more popular on average than clean tracks.
- Extremely short or extremely long songs are less popular; popularity peaks around the mid-range durations.
- The top artists (with at least 20 tracks in the dataset) maintain very high average popularity.

---

## 6. How to run

1. Clone the repository
2. Create and activate a virtual environment (optional but recommended)
3. Install dependencies:

```bash
pip install -r requirements.txt
