from flask import Flask, request, render_template
import pickle
import os
import numpy as np
import requests
from waitress import serve

app = Flask(__name__)

# DB container URL (container name on Docker network)
DB_SERVICE_URL = "http://db_app:5001/add_record"
DB_RECORDS_URL = "http://db_app:5001/records"

# Load Breast Cancer SVC model
model_path = os.path.join(os.path.dirname(__file__), "svc_breast_cancer_model.pkl")
with open(model_path, "rb") as f:
    model = pickle.load(f)

FEATURE_NAMES = [
    "radius_mean", "texture_mean", "perimeter_mean", "area_mean", "smoothness_mean",
    "compactness_mean", "concavity_mean", "concave_points_mean", "symmetry_mean", "fractal_dimension_mean",
    "radius_se", "texture_se", "perimeter_se", "area_se", "smoothness_se",
    "compactness_se", "concavity_se", "concave_points_se", "symmetry_se", "fractal_dimension_se",
    "radius_worst", "texture_worst", "perimeter_worst", "area_worst", "smoothness_worst",
    "compactness_worst", "concavity_worst", "concave_points_worst", "symmetry_worst", "fractal_dimension_worst"
]

DEFAULT_FEATURES = np.array([
    14.0,  # radius_mean placeholder (overridden)
    19.0,  # texture_mean placeholder (overridden)
    90.0,  # perimeter_mean placeholder (overridden)
    600.0, # area_mean placeholder (overridden)
    0.1, 0.15, 0.2, 0.1, 0.18, 0.06,
    1.0, 1.2, 10.0, 80.0, 0.005,
    0.02, 0.03, 0.01, 0.02, 0.004,
    20.0, 25.0, 130.0, 1000.0, 0.12,
    0.25, 0.3, 0.12, 0.25, 0.07
])


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html", values={}, prediction_text=None, instance_id="Web App")

@app.route("/predict", methods=["POST"])
def predict():
    # Extract sample input features from form (4 of the 30 features)
    mean_radius = float(request.form['mean_radius'])
    mean_texture = float(request.form['mean_texture'])
    mean_perimeter = float(request.form['mean_perimeter'])
    mean_area = float(request.form['mean_area'])

    features = DEFAULT_FEATURES.copy()
    features[0] = mean_radius       # radius_mean
    features[1] = mean_texture      # texture_mean
    features[2] = mean_perimeter    # perimeter_mean
    features[3] = mean_area         # area_mean

    # Prepare features for prediction
    features = features.reshape(1, -1)
    prediction = model.predict(features)[0]
    diagnosis = "Malignant" if prediction == 0 else "Benign"

    # Send record to DB container
    try:
        requests.post(DB_SERVICE_URL, json={
            "mean_radius": mean_radius,
            "mean_texture": mean_texture,
            "mean_perimeter": mean_perimeter,
            "mean_area": mean_area,
            "prediction": diagnosis
        }, timeout=5)
    except Exception as e:
        print(f"Error sending to DB container: {e}")

    values = {
        "mean_radius": mean_radius,
        "mean_texture": mean_texture,
        "mean_perimeter": mean_perimeter,
        "mean_area": mean_area
    }

    return render_template(
        "index.html",
        prediction_text=f"Predicted Diagnosis: {diagnosis}",
        values=values,
        instance_id="Web App"
    )

@app.route("/show_records")
def show_records():
    try:
        response = requests.get(DB_RECORDS_URL, timeout=5)
        records = response.json()
    except Exception as e:
        print(f"Error fetching records from DB container: {e}")
        records = []

    return render_template("records.html", records=records)

if __name__ == "__main__":
    serve(app, host="0.0.0.0", port=5002)
