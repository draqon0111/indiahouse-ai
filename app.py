import os
import json
import joblib
import pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

MODEL_PATH = "house_model.pkl"
META_PATH = "model_info.json"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "house_model.pkl not found. First run: python3 train_model.py"
    )

bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
features = bundle["features"]
defaults = bundle.get("sample_defaults", {})

model_info = {}
if os.path.exists(META_PATH):
    with open(META_PATH, "r") as f:
        model_info = json.load(f)


def to_float(data, key, default=0):
    value = data.get(key, default)
    if value == "" or value is None:
        return float(default)
    return float(value)


def format_inr(amount):
    amount = float(amount)
    if amount >= 10000000:
        return f"₹{amount / 10000000:.2f} Cr"
    if amount >= 100000:
        return f"₹{amount / 100000:.2f} Lakh"
    return f"₹{amount:,.0f}"


@app.route("/")
def home():
    return render_template("index.html", model_info=model_info)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json() or {}

        living_area = to_float(data, "living_area")
        lot_area = to_float(data, "lot_area", living_area)
        bedrooms = to_float(data, "bedrooms")
        bathrooms = to_float(data, "bathrooms")
        floors = to_float(data, "floors", 1)
        built_year = to_float(data, "built_year", 2010)
        postal_code = to_float(data, "postal_code", 122001)
        condition = to_float(data, "condition", 3)
        grade = to_float(data, "grade", 7)
        schools = to_float(data, "schools", 2)
        airport_distance = to_float(data, "airport_distance", 50)
        waterfront = to_float(data, "waterfront", 0)
        views = to_float(data, "views", 0)

        if living_area <= 0:
            return jsonify({"success": False, "error": "Living area must be greater than 0."})
        if bedrooms <= 0 or bathrooms <= 0:
            return jsonify({"success": False, "error": "Bedrooms and bathrooms must be greater than 0."})

        input_row = {
            "number of bedrooms": bedrooms,
            "number of bathrooms": bathrooms,
            "living area": living_area,
            "lot area": lot_area,
            "number of floors": floors,
            "waterfront present": waterfront,
            "number of views": views,
            "condition of the house": condition,
            "grade of the house": grade,
            "Area of the house(excluding basement)": to_float(data, "house_area_no_basement", defaults.get("Area of the house(excluding basement)", living_area)),
            "Area of the basement": to_float(data, "basement_area", defaults.get("Area of the basement", 0)),
            "Built Year": built_year,
            "Renovation Year": to_float(data, "renovation_year", defaults.get("Renovation Year", 0)),
            "Postal Code": postal_code,
            "Lattitude": to_float(data, "latitude", defaults.get("Lattitude", 28.61)),
            "Longitude": to_float(data, "longitude", defaults.get("Longitude", 77.20)),
            "living_area_renov": to_float(data, "living_area_renov", defaults.get("living_area_renov", living_area)),
            "lot_area_renov": to_float(data, "lot_area_renov", defaults.get("lot_area_renov", lot_area)),
            "Number of schools nearby": schools,
            "Distance from the airport": airport_distance
        }

        input_data = pd.DataFrame([input_row], columns=features)
        predicted_price = float(model.predict(input_data)[0])

        low = predicted_price * 0.90
        high = predicted_price * 1.10
        price_per_sqft = predicted_price / living_area

        if grade >= 8 and condition >= 4:
            advice = "Premium property estimate based on grade and condition."
        elif condition <= 2:
            advice = "Older/low-condition property estimate. Renovation may improve value."
        else:
            advice = "Fair market estimate based on similar real data patterns."

        return jsonify({
            "success": True,
            "price": round(predicted_price, 2),
            "price_text": format_inr(predicted_price),
            "low": round(low, 2),
            "high": round(high, 2),
            "range_text": f"{format_inr(low)} - {format_inr(high)}",
            "per_sqft": round(price_per_sqft, 2),
            "advice": advice
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


if __name__ == "__main__":
    app.run(debug=True, port=5001)
