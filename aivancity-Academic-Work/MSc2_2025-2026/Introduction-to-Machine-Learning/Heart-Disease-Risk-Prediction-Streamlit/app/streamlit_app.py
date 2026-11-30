import numpy as np
import pandas as pd
import streamlit as st
import joblib

st.set_page_config(page_title="Prédiction maladie cardiaque", layout="centered")
st.title("🫀 Prédiction de maladie cardiaque (Régression Logistique)")

MODEL_PATH = "../models/best_logreg_pipeline.joblib"
THRESH_PATH = "../models/best_threshold.txt"

@st.cache_resource
def load_artifacts():
    model = joblib.load(MODEL_PATH)
    with open(THRESH_PATH, "r", encoding="utf-8") as f:
        threshold = float(f.read().strip())
    return model, threshold

model, threshold = load_artifacts()

st.write(
    "Cette application estime le **risque de maladie cardiaque** à partir des variables cliniques. "
    "La décision est prise avec un **seuil optimisé** pour maximiser le **bénéfice net** (coûts FN/FP)."
)

# ⚠️ Features attendues (dans ton dataset, sans Unnamed: 0)
feature_names = ['age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal']

st.subheader("Entrée des données patient")

inputs = {}
col1, col2 = st.columns(2)

for i, f in enumerate(feature_names):
    with (col1 if i % 2 == 0 else col2):
        if f == "oldpeak":
            inputs[f] = st.number_input(f, value=0.0, step=0.1)
        else:
            inputs[f] = st.number_input(f, value=0.0, step=1.0)

x_patient = pd.DataFrame([inputs])

if st.button("Prédire"):
    proba = float(model.predict_proba(x_patient)[:, 1][0])
    pred = int(proba >= threshold)

    st.subheader("Résultat")
    st.write(f"**Probabilité d'être malade :** {proba:.4f}")
    st.write(f"**Seuil utilisé :** {threshold:.2f}")

    if pred == 1:
        st.error("⚠️ Prédiction : **MALADE (1)**")
    else:
        st.success("✅ Prédiction : **SAIN (0)**")

    # ----------------------------
    # Explication patient (contributions)
    # contribution = coef * valeur standardisée
    # ----------------------------
    st.subheader("Explication (contributions des variables)")

    try:
        # Standardisation via preprocess
        x_std = model.named_steps["preprocess"].transform(x_patient)[0]
        coefs = model.named_steps["model"].coef_[0]
        contrib = coefs * x_std

        exp = pd.DataFrame({
            "variable": feature_names,
            "valeur_patient": x_patient.iloc[0].values,
            "valeur_standardisee": x_std,
            "coefficient": coefs,
            "contribution": contrib,
            "impact_absolu": np.abs(contrib)
        }).sort_values("impact_absolu", ascending=False)

        st.caption("Contribution > 0 : pousse vers 'malade' | Contribution < 0 : pousse vers 'sain'")
        st.dataframe(exp.head(10), width="stretch")

    except Exception as e:
        st.warning(f"Impossible de calculer l'explication : {e}")