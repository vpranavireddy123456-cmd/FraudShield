from fastapi import FastAPI
import joblib
import pandas as pd

app = FastAPI(title="FraudShield API")

model = joblib.load(
    r"C:\Users\vprat\Downloads\archive\creditcard\models\random_forest.pkl"
)

scaler = joblib.load(
    r"C:\Users\vprat\Downloads\archive\creditcard\models\scaler.pkl"
)

@app.get("/")
def home():
    return {"message": "Welcome to FraudShield"}

@app.post("/predict")
def predict_transaction(data: dict):

    transaction = pd.DataFrame([data])

    transaction[["Amount", "Time"]] = scaler.transform(
        transaction[["Amount", "Time"]]
    )

    prediction = model.predict(transaction)[0]
    probability = model.predict_proba(transaction)[0][1]

    result = "Fraud" if prediction == 1 else "Genuine"

    return {
        "prediction": result,
        "fraud_probability": round(float(probability) * 100, 2)
    }