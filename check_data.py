import pandas as pd

DATA_PATH = "data/House Price India.xlsx"

df = pd.read_excel(DATA_PATH, sheet_name=0, header=1)
print("Rows and columns:", df.shape)
print("Columns:")
print(df.columns.tolist())
print("\nFirst 5 rows:")
print(df.head())
