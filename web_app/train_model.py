import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.datasets import load_breast_cancer
import mlflow
import mlflow.sklearn

# Load Breast Cancer dataset
data = load_breast_cancer()
X = pd.DataFrame(data.data, columns=data.feature_names)
y = pd.Series(data.target)

# Split dataset into train and test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Set up MLflow tracking
mlflow.set_tracking_uri(uri="http://127.0.0.1:8081")  # adjust if needed
mlflow.set_experiment("Breast_Cancer_SVC_Experiment")

# Start MLflow run
with mlflow.start_run():
    # Define model and parameters
    C = 1.0
    kernel = "rbf"
    gamma = "scale"
    model = SVC(C=C, kernel=kernel, gamma=gamma, probability=True, random_state=42)
    
    # Train model
    model.fit(X_train, y_train)
    
    # Predict and evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    # Log parameters and metrics
    mlflow.log_params({
        "model_type": "SVC",
        "C": C,
        "kernel": kernel,
        "gamma": gamma
    })
    mlflow.log_metrics({
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1
    })
    
    # Save model locally as pickle
    with open("svc_breast_cancer_model.pkl", "wb") as f:
        pickle.dump(model, f)
    
    # Log model to MLflow
    input_example = X_test.iloc[:5]
    mlflow.sklearn.log_model(
        sk_model=model,
        artifact_path="svc_breast_cancer_model",
        input_example=input_example
    )

    print(f"Model accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print("SVC model trained, evaluated, and logged to MLflow successfully.")
