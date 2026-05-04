import pandas as pd

df = pd.read_csv("data/raw/movies.csv")

print(df.info())
print("\nColumns:")
print(df.columns)

print("\nSample:")
print(df.head())