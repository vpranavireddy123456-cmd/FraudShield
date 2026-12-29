
import streamlit as st
import pandas as pd
import requests
import sqlite3
import os
from datetime import datetime

st.set_page_config(
    page_title="FraudShield",
    page_icon="🛡️",
    layout="wide"
)

DB_PATH = os.path.join("database", "fraud.db")
API_URL = "https://fraudshield-za24.onrender.com/predict"


# DATABASE SETUP
def setup_database():
    os.makedirs("database", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            transaction_time TEXT,
            amount REAL,
            prediction TEXT,
            fraud_probability REAL
        )
    """)

    columns = [
        row[1] for row in
        conn.execute("PRAGMA table_info(prediction_history)").fetchall()
    ]

    if "risk_level" not in columns:
        conn.execute("""
            ALTER TABLE prediction_history
            ADD COLUMN risk_level TEXT DEFAULT 'Not assessed'
        """)

    if "risk_reasons" not in columns:
        conn.execute("""
            ALTER TABLE prediction_history
            ADD COLUMN risk_reasons TEXT DEFAULT ''
        """)

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM prediction_history",
        conn
    )

    conn.close()
    return df


setup_database()


# SIDEBAR
st.sidebar.title("🛡️ FraudShield")

page = st.sidebar.radio(
    "Navigation",
    ["Home", "Detect Fraud", "Dashboard", "About"]
)


# HOME PAGE
if page == "Home":

    st.title("🛡️ Welcome to FraudShield")

    st.subheader("AI-Powered Credit Card Fraud Detection")

    st.write(
        "FraudShield uses Machine Learning and rule-based risk analysis "
        "to identify suspicious transactions."
    )

    st.divider()

    st.subheader("Our Features")

    col1, col2 = st.columns(2)

    col1.info("🤖 Machine Learning Prediction")
    col1.write(
        "Predicts whether a transaction is Fraud or Genuine."
    )

    col2.warning("⚠️ Risk Analysis")
    col2.write(
        "Identifies transactions that need additional verification."
    )

    col1.success("📊 Dashboard")
    col1.write(
        "Displays transaction statistics and charts."
    )

    col2.info("💾 Transaction History")
    col2.write(
        "Stores and displays previous predictions."
    )


# DETECT FRAUD PAGE
elif page == "Detect Fraud":

    st.title("🔍 Transaction Analysis")

    st.caption(
        "Enter transaction features in the same format as the training dataset."
    )

    with st.form("transaction_form"):

        amount = st.number_input(
            "Transaction Amount",
            min_value=0.0,
            value=100.0
        )

        time = st.number_input(
            "Transaction Time",
            min_value=0.0,
            value=10000.0
        )

        st.subheader("Transaction Features")

        features = {}

        for i in range(1, 29):
            features[f"V{i}"] = st.number_input(
                f"V{i}",
                value=0.0,
                key=f"feature_{i}"
            )

        submitted = st.form_submit_button(
            "Analyze Transaction"
        )

    if submitted:

        transaction = {
            "Time": time,
            **features,
            "Amount": amount
        }

        try:

            response = requests.post(
                API_URL,
                json=transaction,
                timeout=30
            )

            response.raise_for_status()

            result = response.json()

            prediction = result["prediction"]

            probability = float(
                result["fraud_probability"]
            )

            # RISK ANALYSIS
            risk_score = 0
            reasons = []

            if amount >= 100000:
                risk_score += 60
                reasons.append(
                    "Very high transaction amount"
                )

            elif amount >= 50000:
                risk_score += 30
                reasons.append(
                    "High transaction amount"
                )

            if prediction == "Fraud":
                risk_score += 30
                reasons.append(
                    "Machine Learning model detected fraud"
                )

            if probability >= 50:
                risk_score += 20
                reasons.append(
                    "High ML fraud probability"
                )

            elif probability >= 20:
                risk_score += 10
                reasons.append(
                    "Elevated ML fraud probability"
                )

            risk_score = min(risk_score, 100)

            if risk_score >= 60:
                risk_level = "High"

            elif risk_score >= 30:
                risk_level = "Medium"

            else:
                risk_level = "Low"

            # DISPLAY RESULTS
            st.divider()

            st.header("Analysis Results")

            st.subheader(
                "🤖 Machine Learning Prediction"
            )

            if prediction == "Fraud":
                st.error("Fraud Transaction Predicted")

            else:
                st.success("Genuine Transaction Predicted")

            st.metric(
                "ML Fraud Probability",
                f"{probability:.2f}%"
            )

            st.divider()

            st.subheader(
                "⚠️ Rule-Based Risk Analysis"
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Risk Score",
                f"{risk_score}/100"
            )

            if risk_level == "High":
                col2.error("HIGH RISK")

            elif risk_level == "Medium":
                col2.warning("MEDIUM RISK")

            else:
                col2.success("LOW RISK")

            if reasons:

                st.write("**Reasons for Risk:**")

                for reason in reasons:
                    st.write("- " + reason)

            else:
                st.write(
                    "No additional risk indicators detected."
                )

            if risk_level == "High":
                st.error(
                    "Manual verification recommended."
                )

            elif risk_level == "Medium":
                st.warning(
                    "Additional verification is recommended."
                )

            else:
                st.success(
                    "No additional rule-based warning."
                )

            # SAVE TO DATABASE
            conn = sqlite3.connect(DB_PATH)

            history = pd.DataFrame([{
                "transaction_time": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "amount": amount,
                "prediction": prediction,
                "fraud_probability": probability,
                "risk_level": risk_level,
                "risk_reasons": "; ".join(reasons)
            }])

            history.to_sql(
                "prediction_history",
                conn,
                if_exists="append",
                index=False
            )

            conn.close()

            st.success(
                "Transaction analysis saved successfully!"
            )

        except Exception as e:

            st.error(f"Error: {e}")


# DASHBOARD PAGE
elif page == "Dashboard":

    st.title("📊 FraudShield Dashboard")

    df = get_history()

    if not df.empty:

        total = len(df)

        fraud = len(
            df[df["prediction"] == "Fraud"]
        )

        genuine = len(
            df[df["prediction"] == "Genuine"]
        )

        high_risk = len(
            df[df["risk_level"] == "High"]
        )

        medium_risk = len(
            df[df["risk_level"] == "Medium"]
        )

        low_risk = len(
            df[df["risk_level"] == "Low"]
        )

        # SUMMARY
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Transactions", total)
        col2.metric("Genuine", genuine)
        col3.metric("Fraud", fraud)
        col4.metric("High Risk", high_risk)

        st.divider()

        # TRANSACTION CHART
        st.subheader("Transaction Distribution")

        chart_data = pd.DataFrame({
            "Type": ["Genuine", "Fraud"],
            "Count": [genuine, fraud]
        })

        st.bar_chart(
            chart_data.set_index("Type")
        )

        # RISK CHART
        st.subheader("Risk Level Distribution")

        risk_data = pd.DataFrame({
            "Risk Level": ["High", "Medium", "Low"],
            "Count": [
                high_risk,
                medium_risk,
                low_risk
            ]
        })

        st.bar_chart(
            risk_data.set_index("Risk Level")
        )

        # TRANSACTION HISTORY
        st.subheader("Transaction History")

        col1, col2 = st.columns(2)

        with col1:

            prediction_filter = st.selectbox(
                "Filter by Prediction",
                ["All", "Fraud", "Genuine"]
            )

        with col2:

            risk_filter = st.selectbox(
                "Filter by Risk",
                ["All", "High", "Medium", "Low"]
            )

        filtered_df = df.copy()

        if prediction_filter != "All":

            filtered_df = filtered_df[
                filtered_df["prediction"] == prediction_filter
            ]

        if risk_filter != "All":

            filtered_df = filtered_df[
                filtered_df["risk_level"] == risk_filter
            ]

        filtered_df = filtered_df.sort_values(
            "transaction_time",
            ascending=False
        )

        st.dataframe(
            filtered_df,
            use_container_width=True
        )

        # CSV DOWNLOAD
        csv = filtered_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Filtered History",
            data=csv,
            file_name="FraudShield_History.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No transactions available. Analyze a transaction first."
        )


# ABOUT PAGE
elif page == "About":

    st.title("About FraudShield")

    st.write(
        "FraudShield is a Machine Learning based "
        "credit card fraud detection project."
    )

    st.subheader("Technologies Used")

    st.write("""
    - Python
    - Pandas
    - Scikit-learn
    - Random Forest Classifier
    - FastAPI
    - Streamlit
    - SQLite
    """)

    st.subheader("Two-Level Transaction Analysis")

    st.write("""
    1. Machine Learning Prediction:
       Predicts whether a transaction is Fraud or Genuine.

    2. Risk Analysis:
       Applies additional rules to identify transactions
       that may require manual verification.

    3. Transaction History:
       Stores previous predictions in SQLite database.
    """)
