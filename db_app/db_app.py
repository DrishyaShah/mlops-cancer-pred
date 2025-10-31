import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from waitress import serve

app = Flask(__name__)

# Create instance folder inside db_app if it doesn't exist
instance_path = os.path.join(os.path.dirname(__file__), "instance")
os.makedirs(instance_path, exist_ok=True)

# Store SQLite DB inside the instance folder
DB_FILE = os.path.join(instance_path, "records.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_FILE}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Table for Breast Cancer prediction records
class PredictionRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mean_radius = db.Column(db.Float, nullable=False)
    mean_texture = db.Column(db.Float, nullable=False)
    mean_perimeter = db.Column(db.Float, nullable=False)
    mean_area = db.Column(db.Float, nullable=False)
    prediction = db.Column(db.String(50), nullable=False)

@app.route("/add_record", methods=["POST"])
def add_record():
    data = request.get_json()
    record = PredictionRecord(
        mean_radius=data['mean_radius'],
        mean_texture=data['mean_texture'],
        mean_perimeter=data['mean_perimeter'],
        mean_area=data['mean_area'],
        prediction=data['prediction']
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({"message": "Record added successfully"}), 201

@app.route("/records", methods=["GET"])
def get_records():
    records = PredictionRecord.query.all()
    return jsonify([
        {
            "id": r.id,
            "mean_radius": r.mean_radius,
            "mean_texture": r.mean_texture,
            "mean_perimeter": r.mean_perimeter,
            "mean_area": r.mean_area,
            "prediction": r.prediction
        } for r in records
    ]), 200

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    serve(app, host="0.0.0.0", port=5001)
