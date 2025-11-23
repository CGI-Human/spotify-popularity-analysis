import pandas as pd

# Load dataset
df = pd.read_csv("../data/dataset.csv")

# Drop useless index column
df.drop(columns=["Unnamed: 0"], inplace=True)

# Check for missing values
print(df.isnull().sum())

# Save cleaned file
df.to_csv("../data/spotify_clean.csv", index=False)
# Drop the 3 rows with missing text fields
df.dropna(subset=["artists", "album_name", "track_name"], inplace=True)

# Verify
print("After cleanup:", df.shape)
