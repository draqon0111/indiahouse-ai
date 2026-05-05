import os
import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

DATA_PATH = os.path.join("data", "House Price India.xlsx")
MODEL_PATH = "house_model.pkl"
META_PATH = "model_info.json"

# This Excel file has the real header on row 2, so header=1 is required.
df = pd.read_excel(DATA_PATH, sheet_name=0, header=1)

# Clean column names for safety.
df.columns = [str(col).strip() for col in df.columns]

features = [
    "number of bedrooms",
    "number of bathrooms",
    "living area",
    "lot area",
    "number of floors",
    "waterfront present",
    "number of views",
    "condition of the house",
    "grade of the house",
    "Area of the house(excluding basement)",
    "Area of the basement",
    "Built Year",
    "Renovation Year",
    "Postal Code",
    "Lattitude",
    "Longitude",
    "living_area_renov",
    "lot_area_renov",
    "Number of schools nearby",
    "Distance from the airport"
]

target = "Price"

required_columns = features + [target]
missing = [col for col in required_columns if col not in df.columns]
if missing:
    raise ValueError(f"Missing columns in Excel file: {missing}")

# Keep only required numeric columns and remove invalid rows.
df = df[required_columns].copy()
for col in required_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna()
df = df[df[target] > 0]
df = df[df["living area"] > 0]

X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(
    n_estimators=250,
    random_state=42,
    n_jobs=-1,
    max_depth=18
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)
r2 = r2_score(y_test, predictions)
mae = mean_absolute_error(y_test, predictions)

bundle = {
    "model": model,
    "features": features,
    "sample_defaults": {
        "living_area_renov": float(df["living_area_renov"].median()),
        "lot_area_renov": float(df["lot_area_renov"].median()),
        "Lattitude": float(df["Lattitude"].median()),
        "Longitude": float(df["Longitude"].median()),
        "Area of the house(excluding basement)": float(df["Area of the house(excluding basement)"].median()),
        "Area of the basement": float(df["Area of the basement"].median()),
        "Renovation Year": 0.0
    }
}

joblib.dump(bundle, MODEL_PATH)

model_info = {
    "rows_used": int(len(df)),
    "r2_score": round(float(r2), 4),
    "mean_absolute_error": round(float(mae), 2),
    "price_min": int(df[target].min()),
    "price_max": int(df[target].max()),
    "price_median": int(df[target].median()),
    "features": features
}

with open(META_PATH, "w") as f:
    json.dump(model_info, f, indent=2)

print("✅ Real house price model trained successfully.")
print(f"Rows used: {len(df)}")
print(f"R2 score: {r2:.4f}")
print(f"Mean Absolute Error: ₹{mae:,.0f}")
print(f"Saved: {MODEL_PATH}")
