from pathlib import Path
import json
import joblib
import pandas as pd
import numpy as np
import sklearn

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "blood_demand.csv"
ML_DIR = BASE_DIR / "ml"

ML_DIR.mkdir(exist_ok=True)

# Load dataset
if not DATA_PATH.exists():
    raise FileNotFoundError(
        "Run generate_dataset.py first."
    )

df = pd.read_csv(DATA_PATH)

features = [
    "year",
    "month",
    "city",
    "blood_group"
]

# Split training and testing data
train_data = df[df["year"] < 2026]
test_data = df[df["year"] == 2026]

X_train = train_data[features]
y_train = train_data["demand_units"]

X_test = test_data[features]
y_test = test_data["demand_units"]

# Data preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            ["city", "blood_group"]
        ),
        (
            "numerical",
            "passthrough",
            ["year", "month"]
        )
    ]
)

# Random Forest Regression
regressor = RandomForestRegressor(
    n_estimators=150,
    max_depth=12,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", regressor)
    ]
)

print("\nTraining LifeLink ML model...")

# Train model
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

# Baseline comparison
baseline_predictions = np.full(
    len(y_test),
    y_train.mean()
)

baseline_mae = mean_absolute_error(
    y_test,
    baseline_predictions
)

# Store model metrics
metrics = {
    "model_name": "Random Forest Regressor",
    "dataset_type": "Synthetic",
    "total_records": int(len(df)),
    "training_records": int(len(X_train)),
    "testing_records": int(len(X_test)),
    "training_period": "2020-2025",
    "testing_period": "2026",
    "mae": round(float(mae), 2),
    "rmse": round(float(rmse), 2),
    "r2": round(float(r2), 4),
    "baseline_mae": round(float(baseline_mae), 2),
    "n_estimators": 150,
    "sklearn_version": sklearn.__version__
}

# Refit model using all synthetic records
model.fit(df[features], df["demand_units"])

# Save trained model
model_path = ML_DIR / "demand_model.joblib"

joblib.dump(model, model_path)

# Save evaluation metrics
metrics_path = ML_DIR / "model_metrics.json"

with open(metrics_path, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)

# Display results
print("\n===================================")
print(" LifeLink ML Training Results")
print("===================================")

print("Model: Random Forest Regressor")
print("Total records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))
print("Baseline MAE:", round(baseline_mae, 2))

print("\nModel saved successfully!")
print("Model location:", model_path)
print("Metrics location:", metrics_path)
print("\nSynthetic demonstration only.")