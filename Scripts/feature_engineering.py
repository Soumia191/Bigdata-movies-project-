import pandas as pd

# Load cleaned data
df = pd.read_csv("data/silver/movies_clean.csv")

print("Start:", df.shape)

# -------------------------
# 1. Extract year
# -------------------------
df["release_date"] = pd.to_datetime(df["release_date"])
df["year"] = df["release_date"].dt.year

# -------------------------
# 2. Top films (rating)
# -------------------------
top_films = df.sort_values(by="vote_average", ascending=False)[
    ["title", "vote_average", "vote_count"]
].head(10)

# -------------------------
# 3. Most popular films
# -------------------------
popular_films = df.sort_values(by="popularity", ascending=False)[
    ["title", "popularity"]
].head(10)

# -------------------------
# 4. Films per year
# -------------------------
films_per_year = df.groupby("year").size().reset_index(name="count")

# -------------------------
# 5. Average rating per year
# -------------------------
avg_rating_year = df.groupby("year")["vote_average"].mean().reset_index()

# -------------------------
# 6. Save Gold Layer
# -------------------------
top_films.to_csv("data/gold/top_films.csv", index=False)
popular_films.to_csv("data/gold/popular_films.csv", index=False)
films_per_year.to_csv("data/gold/films_per_year.csv", index=False)
avg_rating_year.to_csv("data/gold/avg_rating_year.csv", index=False)

print("Gold Layer created ✅")