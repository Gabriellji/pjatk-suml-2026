import streamlit as st
import joblib
import numpy as np
import pandas as pd

# Load the trained model
@st.cache_resource
def load_model():
    return joblib.load('models/best_lgbm_model.joblib')

model = load_model()

# Title of the app
st.title("🏦 Loan Default Prediction System")
st.write("Credit scoring tool for assessing client default risk")

st.divider()

# Create input form
st.header("Client Information")

col1, col2, col3 = st.columns(3)

with col1:
    age = st.number_input("Age", min_value=18, max_value=100, value=35, step=1)
    income = st.number_input("Annual Income ($)", min_value=0, max_value=1000000, value=50000, step=1000)
    loan_amount = st.number_input("Loan Amount ($)", min_value=0, max_value=500000, value=20000, step=1000)

with col2:
    credit_score = st.number_input("Credit Score", min_value=300, max_value=850, value=650, step=1)
    months_employed = st.number_input("Months Employed", min_value=0, max_value=600, value=36, step=1)
    num_credit_lines = st.number_input("Number of Credit Lines", min_value=0, max_value=20, value=3, step=1)

with col3:
    interest_rate = st.number_input("Interest Rate (%)", min_value=0.0, max_value=30.0, value=10.0, step=0.1)
    loan_term = st.number_input("Loan Term (months)", min_value=1, max_value=360, value=36, step=1)
    dti_ratio = st.number_input("Debt-to-Income Ratio", min_value=0.0, max_value=1.0, value=0.3, step=0.01)

st.divider()

# Prediction button
if st.button("🔍 Assess Default Risk", type="primary", use_container_width=True):
    # Create input array in the correct order
    input_data = np.array([[age, income, loan_amount, credit_score, months_employed, 
                           num_credit_lines, interest_rate, loan_term, dti_ratio]])
    
    # Make prediction
    prediction = model.predict(input_data)[0]
    prediction_proba = model.predict_proba(input_data)[0]
    
    # Display results
    st.header("Assessment Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if prediction == 1:
            st.error("⚠️ HIGH RISK - Client likely to default")
            st.metric("Default Probability", f"{prediction_proba[1]:.1%}")
        else:
            st.success("✅ LOW RISK - Client unlikely to default")
            st.metric("Default Probability", f"{prediction_proba[1]:.1%}")
    
    with col2:
        st.metric("No Default Probability", f"{prediction_proba[0]:.1%}")
        
        # Risk level indicator
        risk_score = prediction_proba[1] * 100
        if risk_score < 30:
            risk_level = "Low Risk"
            risk_color = "green"
        elif risk_score < 60:
            risk_level = "Medium Risk"
            risk_color = "orange"
        else:
            risk_level = "High Risk"
            risk_color = "red"
        
        st.markdown(f"**Risk Level:** :{risk_color}[{risk_level}]")
    
    # Show input summary
    st.subheader("Input Summary")
    summary_df = pd.DataFrame({
        'Feature': ['Age', 'Income', 'Loan Amount', 'Credit Score', 'Months Employed', 
                   'Credit Lines', 'Interest Rate', 'Loan Term', 'DTI Ratio'],
        'Value': [age, f"${income:,}", f"${loan_amount:,}", credit_score, months_employed,
                 num_credit_lines, f"{interest_rate}%", f"{loan_term} months", f"{dti_ratio:.2f}"]
    })
    st.dataframe(summary_df, use_container_width=True, hide_index=True)