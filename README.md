CHURNIQ - CUSTOMER CHURN WEBSITE
================================

# PAGES INCLUDED
- Overview: project introduction and headline metrics
- Analytics dashboard: KPI cards, Chart.js visuals and KPI definitions
- Churn prediction: customer input form connected to Flask /predict
- Business insights: retention ideas and a copyable SQL example
- Model & methodology: training workflow, model configuration and validation notes
- About project: technology stack and file responsibilities

# RUN LOCALLY
1. Extract this ZIP into your project folder.
2. Copy your compatible churn_model.pkl into the same folder as api.py.
3. Open a terminal in this folder.
4. Create/activate a virtual environment if desired.
5. Install packages:
       pip install -r requirements.txt
6. Start the website:
       python api.py
7. Open http://127.0.0.1:5000

# IMPORTANT MODEL COMPATIBILITY NOTE
The supplied form collects these 12 columns:
Country, State, City, Gender, Senior Citizen, Dependents, Tenure Months,
Streaming TV, Streaming Movies, Payment Method, Monthly Charges, Total Charges.

The original Index.py you shared trains using all remaining columns in the workbook.
If the saved model expects extra fields, the form cannot correctly call it.
Retrain the model using the same 12 feature columns, or add every required field to
the form. The API detects missing expected columns and displays an explanatory error.

The model's target labels may be strings such as "Churn" / "Stayed" rather than 1 / 0.
The updated API checks the class label instead of assuming prediction == 1.

# DASHBOARD DATA
The dashboard examples are static demonstration values and are not connected to MySQL.
Replace them with validated SQL query results before presenting as live business metrics.
The "Churn by tenure" and "Payment method" charts are explicitly illustrative.

# SECURITY / DEPLOYMENT
- Set a random secret key in api.py before deployment.
- Turn debug=False in production.
- Do not expose customer data in logs.
- Use a production WSGI server for deployment.
