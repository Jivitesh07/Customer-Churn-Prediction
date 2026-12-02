from pathlib import Path
import pickle
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "churn_model.pkl"

app = Flask(__name__)
app.secret_key = "replace-this-with-a-random-secret-key"

FEATURE_COLUMNS = [
    "Country", "State", "City", "Gender", "Senior Citizen", "Dependents",
    "Tenure Months", "Streaming TV", "Streaming Movies", "Payment Method",
    "Monthly Charges", "Total Charges"
]

try:
    with MODEL_PATH.open("rb") as f:
        model = pickle.load(f)
    MODEL_ERROR = None
    print("Model loaded successfully.")
except Exception as exc:
    model = None
    MODEL_ERROR = str(exc)
    print(f"Model could not be loaded: {exc}")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "GET":
        return render_template("predict.html", prediction=None)

    if model is None:
        flash("The trained model could not be loaded. Place churn_model.pkl beside api.py and restart Flask.", "error")
        return redirect(url_for("predict"))

    try:
        row = {
            "Country": request.form.get("country", "").strip(),
            "State": request.form.get("state", "").strip(),
            "City": request.form.get("city", "").strip(),
            "Gender": request.form.get("gender", ""),
            "Senior Citizen": request.form.get("senior", ""),
            "Dependents": request.form.get("dependents", ""),
            "Tenure Months": int(request.form.get("tenure", "0")),
            "Streaming TV": request.form.get("tv", ""),
            "Streaming Movies": request.form.get("movies", ""),
            "Payment Method": request.form.get("payment", ""),
            "Monthly Charges": float(request.form.get("monthly", "0")),
            "Total Charges": float(request.form.get("total", "0")),
        }
        if not row["Country"] or not row["State"] or not row["City"]:
            raise ValueError("Country, state, and city are required.")
        if not 0 <= row["Tenure Months"] <= 100:
            raise ValueError("Tenure months must be between 0 and 100.")
        if row["Monthly Charges"] < 0 or row["Total Charges"] < 0:
            raise ValueError("Charges cannot be negative.")

        # This app expects the model to be trained on the same 12 columns.
        expected = list(getattr(model, "feature_names_in_", FEATURE_COLUMNS))
        missing = [c for c in expected if c not in row]
        if missing:
            raise ValueError(
                "Your saved model expects additional columns not present in this form: "
                + ", ".join(missing)
                + ". Retrain it using the feature list in Index.py included with this website."
            )

        input_df = pd.DataFrame([{c: row[c] for c in expected}])
        prediction = model.predict(input_df)[0]
        classes = list(getattr(model, "classes_", []))
        probability = None
        churn_probability = None
        if hasattr(model, "predict_proba"):
            probs = model.predict_proba(input_df)[0]
            probability = float(max(probs)) * 100
            churn_labels = {"churn", "1", "yes", "true", "customer will churn"}
            churn_idx = next((i for i, cls in enumerate(classes)
                              if str(cls).strip().lower() in churn_labels), None)
            if churn_idx is not None:
                churn_probability = float(probs[churn_idx]) * 100

        prediction_text = str(prediction).strip().lower()
        churn_labels = {"churn", "1", "yes", "true", "customer will churn"}
        is_churn = prediction_text in churn_labels
        result = "Customer likely to churn" if is_churn else "Customer likely to stay"
        score = churn_probability if churn_probability is not None else probability

        return render_template(
            "predict.html",
            prediction=result,
            is_churn=is_churn,
            churn_probability=round(score, 1) if score is not None else None,
            customer=row,
        )
    except (ValueError, TypeError) as exc:
        flash(str(exc), "error")
        return redirect(url_for("predict"))


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/insights")
def insights():
    return render_template("insights.html")


@app.route("/model")
def model_info():
    return render_template("model.html", model_loaded=model is not None, model_error=MODEL_ERROR)


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
