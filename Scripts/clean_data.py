import pandas as pd

# Load data
df = pd.read_csv("data/raw/movies.csv")

print("Before cleaning:", df.shape)

# -------------------------
# 1. Drop useless columns
# -------------------------
df = df.drop(columns=["index", "homepage", "crew"])

# -------------------------
# 2. Handle missing values
# -------------------------

# Supprimer les lignes dont les informations essentielles sont manquantes
df = df.dropna(subset=["genres", "overview", "release_date", "director"])

# Remplir certaines valeurs manquantes
df["tagline"] = df["tagline"].fillna("No tagline")
df["keywords"] = df["keywords"].fillna("")

# -------------------------
# 3. Convert date
# -------------------------
df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")

# Supprimer les lignes dont la date n'a pas pu être convertie
df = df.dropna(subset=["release_date"])

# -------------------------
# 4. Clean genres (optional basic)
# -------------------------
df["genres"] = df["genres"].str.replace("[", "", regex=False)
df["genres"] = df["genres"].str.replace("]", "", regex=False)

# -------------------------
# 5. Remove duplicates
# -------------------------
df = df.drop_duplicates()

# -------------------------
# 6. Save cleaned data
# -------------------------
df.to_csv("data/silver/movies_clean.csv", index=False)

print("After cleaning:", df.shape)
print("Cleaning done ✅")