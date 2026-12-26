# Section B - Task 1: Save & Load a Delivery Time Predictor
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "delivery_model.joblib")
FEATURES = ["distance_km", "num_items", "rain_flag"]


def main():
    np.random.seed(42)
    n_rows = 120  # >= 100 rows

    distance_km = np.round(np.random.uniform(0.5, 15.0, size=n_rows), 2)
    num_items = np.random.randint(1, 10, size=n_rows)
    rain_flag = np.random.choice([0, 1], size=n_rows, p=[0.75, 0.25])
    noise = np.random.normal(0, 2.2, size=n_rows)

    delivery_time_min = 12.0 + 2.8 * distance_km + 1.5 * num_items + 8.0 * rain_flag + noise

    df = pd.DataFrame({
        "distance_km": distance_km,
        "num_items": num_items,
        "rain_flag": rain_flag,
        "delivery_time_min": delivery_time_min,
    })

    X = df[FEATURES]
    y = df["delivery_time_min"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
    print(f"Dataset shape     : {df.shape}")
    print(f"Test Split RMSE   : {rmse:.4f} minutes")

    joblib.dump(model, MODEL_PATH)
    size_kb = os.path.getsize(MODEL_PATH) / 1024.0
    print(f"Saved model to '{os.path.basename(MODEL_PATH)}' ({size_kb:.2f} KB)")

    # Reload model and verify identical prediction on a new sample
    reloaded_model = joblib.load(MODEL_PATH)
    new_sample = pd.DataFrame([[6.5, 3, 1]], columns=FEATURES)
    orig_pred = float(model.predict(new_sample)[0])
    reloaded_pred = float(reloaded_model.predict(new_sample)[0])

    print(f"New sample        : distance_km=6.5, num_items=3, rain_flag=1")
    print(f"Original pred     : {orig_pred:.6f} min")
    print(f"Reloaded pred     : {reloaded_pred:.6f} min")

    try:
        assert np.isclose(orig_pred, reloaded_pred, atol=1e-12)
        print("Verification      : PASS")
    except AssertionError:
        print("Verification      : FAIL")


if __name__ == "__main__":
    main()
