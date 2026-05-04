import pandas as pd
import os
import sys
from sqlalchemy import text
from sqlalchemy import create_engine

# Connection params (override with env vars if needed)
PG_USER = os.getenv("PGUSER", "admin")
PG_PASSWORD = os.getenv("PGPASSWORD", "admin")
PG_HOST = os.getenv("PGHOST", "127.0.0.1")
PG_PORT = os.getenv("PGPORT", "5433")
PG_DB = os.getenv("PGDATABASE", "movies_db")

DATABASE_URL = (
    f"postgresql+psycopg2://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DB}"
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print(f"✅ Connected to PostgreSQL at {PG_HOST}:{PG_PORT}/{PG_DB}")
except Exception as exc:
    print("❌ PostgreSQL connection failed.")
    print(
        "Hint: check Docker port mapping and credentials. "
        f"Current target = {PG_HOST}:{PG_PORT}/{PG_DB}"
    )
    print(f"Details: {repr(exc)}")
    sys.exit(1)

df = pd.read_csv("Data/Silver/movies_clean.csv")

print(df.head())

df.to_sql(
    "movies_clean",
    engine,
    if_exists="replace",
    index=False
)

print("✅ Data inserted into PostgreSQL (movies_clean)")