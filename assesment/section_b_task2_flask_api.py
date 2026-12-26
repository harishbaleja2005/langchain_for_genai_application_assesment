# Section B - Task 2: Flask REST API for Order Predictions
import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "delivery_model.joblib")
REQUIRED_FIELDS = ["distance_km", "num_items", "rain_flag"]

# Load model once at application startup (NOT inside the route handler)
model = joblib.load(MODEL_PATH)


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid or missing JSON body.",
            "required_fields": REQUIRED_FIELDS
        }), 400

    missing = [field for field in REQUIRED_FIELDS if field not in data]
    if missing:
        return jsonify({
            "error": f"Missing required field(s): {', '.join(missing)}",
            "required_fields": REQUIRED_FIELDS
        }), 400

    try:
        distance_km = float(data["distance_km"])
        num_items = int(data["num_items"])
        rain_flag = int(data["rain_flag"])
    except (ValueError, TypeError) as exc:
        return jsonify({"error": f"Invalid field type: {exc}"}), 400

    input_df = pd.DataFrame(
        [[distance_km, num_items, rain_flag]],
        columns=REQUIRED_FIELDS
    )
    pred_min = round(float(model.predict(input_df)[0]), 1)
    return jsonify({
        "predicted_delivery_time_min": pred_min
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
