import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text

# 1. connect DB
engine = create_engine(
    "postgresql+psycopg2://admin:admin@127.0.0.1:5433/movies_db"
)

print("✅ Connected")

# 2. RAW
df_raw = pd.read_csv("Data/Raw/movies.csv")
df_raw.to_sql("movies_raw", engine, if_exists="replace", index=False)
print("✅ RAW loaded")

# 3. SILVER
df_silver = pd.read_csv("Data/Silver/movies_clean.csv")
df_silver.to_sql("movies_silver", engine, if_exists="replace", index=False)
print("✅ SILVER loaded")

# 4. GOLD
gold_query = """
CREATE TABLE IF NOT EXISTS movies_gold AS
SELECT 
    title,
    vote_average,
    popularity,
    director,
    release_date
FROM movies_silver
WHERE vote_average IS NOT NULL;
"""

with engine.begin() as conn:
    conn.execute(text(gold_query))

print("✅ GOLD created")