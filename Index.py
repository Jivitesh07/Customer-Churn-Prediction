from pathlib import Path
import pickle
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# Update this path to the location of your workbook.
DATA_PATH = Path(r"C:\Users\ASUS TUF\Downloads\Telco_customer_churn.xlsx")
OUTPUT_PATH = Path(__file__).resolve().parent / "churn_model.pkl"

FEATURE_COLUMNS = [
    "Country", "State", "City", "Gender", "Senior Citizen", "Dependents",
    "Tenure Months", "Streaming TV", "Streaming Movies", "Payment Method",
    "Monthly Charges", "Total Charges"
]
NUMERIC_COLUMNS = ["Tenure Months", "Monthly Charges", "Total Charges"]
CATEGORICAL_COLUMNS = [c for c in FEATURE_COLUMNS if c not in NUMERIC_COLUMNS]

df = pd.read_excel(DATA_PATH, engine="openpyxl")
df.columns = df.columns.str.strip()
df.replace(r"^\s*$", np.nan, regex=True, inplace=True)
df.drop_duplicates(inplace=True)

target_candidates = [c for c in df.columns if c.startswith("Churn Rate")]
if not target_candidates:
    raise ValueError("Could not find a target column beginning with 'Churn Rate'.")
target = target_candidates[0]

missing = [c for c in FEATURE_COLUMNS if c not in df.columns]
if missing:
    raise ValueError(f"Dataset is missing required feature columns: {missing}")

data = df[FEATURE_COLUMNS + [target]].copy()
for col in NUMERIC_COLUMNS:
    data[col] = pd.to_numeric(data[col], errors="coerce")
    data[col] = data[col].fillna(data[col].median())
for col in CATEGORICAL_COLUMNS:
    data[col] = data[col].fillna("Unknown").astype(str)
data[target] = data[target].astype(str).str.strip()
data = data[data[target].ne("")]

X = data[FEATURE_COLUMNS]
y = data[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLUMNS),
        ("num", "passthrough", NUMERIC_COLUMNS),
    ],
    remainder="drop",
)

classifier = RandomForestClassifier(
    n_estimators=500,
    max_depth=15,
    min_samples_leaf=2,
    min_samples_split=5,
    class_weight="balanced",
    random_state=42,
)

model = Pipeline([("preprocessor", preprocessor), ("classifier", classifier)])
model.fit(X_train, y_train)

predictions = model.predict(X_test)
print("Training feature columns:", FEATURE_COLUMNS)
print("Target classes:", list(model.classes_))
print("Test accuracy:", round(accuracy_score(y_test, predictions), 4))
print(classification_report(y_test, predictions, zero_division=0))
print("Confusion matrix:\n", confusion_matrix(y_test, predictions))

# ROC-AUC is computed only when the target has exactly two classes.
if len(model.classes_) == 2 and hasattr(model, "predict_proba"):
    probabilities = model.predict_proba(X_test)[:, 1]
    try:
        print("ROC-AUC:", round(roc_auc_score(y_test, probabilities), 4))
    except ValueError as exc:
        print("ROC-AUC unavailable:", exc)

with OUTPUT_PATH.open("wb") as f:
    pickle.dump(model, f)
print(f"Saved compatible model to: {OUTPUT_PATH}")