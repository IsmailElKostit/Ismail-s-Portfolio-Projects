import os
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import wandb
wandb.login()  # key REDACTED during recovery - use WANDB_API_KEY env var

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve, precision_recall_curve,
    average_precision_score
)

# -----------------------------
# Helpers
# -----------------------------
def find_latest_rf_model(models_dir="models"):
    files = [f for f in os.listdir(models_dir) if f.endswith(".pkl")]
    # garder seulement random_forest_*.pkl
    files = [f for f in files if f.startswith("random_forest_")]
    # ignorer training_summary
    files = [f for f in files if not f.startswith("training_summary_")]
    if not files:
        raise FileNotFoundError("Aucun modèle random_forest_*.pkl trouvé dans models/")
    files.sort()
    return os.path.join(models_dir, files[-1])

def load_payload(path):
    try:
        import joblib
        return joblib.load(path)
    except Exception:
        with open(path, "rb") as f:
            return pickle.load(f)

def make_features_numeric(X: pd.DataFrame) -> pd.DataFrame:
    X = X.copy()
    for col in X.columns:
        if pd.api.types.is_numeric_dtype(X[col]):
            continue
        parsed = pd.to_datetime(X[col], errors="coerce", format="ISO8601")
        if parsed.notna().mean() >= 0.6:
            X[col] = (parsed.astype("int64") // 10**9).astype("float")
        else:
            X[col] = X[col].astype("category").cat.codes.astype("float")
    X = X.replace([np.inf, -np.inf], np.nan).fillna(0)
    return X

def plot_confusion_matrix(cm):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.imshow(cm)
    ax.set_title("Confusion Matrix")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, str(v), ha="center", va="center")
    plt.tight_layout()
    return fig

def plot_roc_curve(y_true, y_prob):
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label="ROC")
    ax.plot([0, 1], [0, 1], linestyle="--")
    ax.set_title("ROC Curve")
    ax.set_xlabel("FPR")
    ax.set_ylabel("TPR")
    ax.legend()
    plt.tight_layout()
    return fig

def plot_pr_curve(y_true, y_prob):
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(recall, precision, label="PR")
    ax.set_title("Precision-Recall Curve")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend()
    plt.tight_layout()
    return fig

# -----------------------------
# MAIN
# -----------------------------
def main():
    DATA_PATH = "data/processed/featured_data.csv"
    TARGET = "failure_within_24h"

    if not os.path.exists(DATA_PATH):
        raise SystemExit(f"Dataset introuvable: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    if TARGET not in df.columns:
        TARGET = df.columns[-1]
        print(f"⚠️ target fallback => {TARGET}")

    X = df.drop(columns=[TARGET])
    y = df[TARGET]

    X = make_features_numeric(X)

    stratify = y if len(np.unique(y)) >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )

    model_path = find_latest_rf_model("models")
    payload = load_payload(model_path)
    model = payload["model"] if isinstance(payload, dict) and "model" in payload else payload
    timestamp = payload.get("timestamp", "unknown") if isinstance(payload, dict) else "unknown"

    # ✅ Start W&B run
    wandb.init(
        project="industrial-failure-prediction",
        name=f"random_forest_{timestamp}",
        config={
            "model": "random_forest",
            "data": DATA_PATH,
            "target": TARGET,
            "test_size": 0.2,
            "random_state": 42
        },
    )

    # predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred.astype(float)

    # metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    auc_val = roc_auc_score(y_test, y_prob) if len(np.unique(y_test)) == 2 else None
    ap_val = average_precision_score(y_test, y_prob) if len(np.unique(y_test)) == 2 else None

    wandb.log({
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "auc": auc_val if auc_val is not None else 0.0,
        "avg_precision": ap_val if ap_val is not None else 0.0
    })

    # plots
    cm = confusion_matrix(y_test, y_pred)
    fig_cm = plot_confusion_matrix(cm)
    wandb.log({"confusion_matrix": wandb.Image(fig_cm)})
    plt.close(fig_cm)

    if len(np.unique(y_test)) == 2:
        fig_roc = plot_roc_curve(y_test, y_prob)
        wandb.log({"roc_curve": wandb.Image(fig_roc)})
        plt.close(fig_roc)

        fig_pr = plot_pr_curve(y_test, y_prob)
        wandb.log({"pr_curve": wandb.Image(fig_pr)})
        plt.close(fig_pr)

    # optional: log model file as artifact
    artifact = wandb.Artifact(name=f"random_forest_{timestamp}", type="model")
    artifact.add_file(model_path)
    wandb.log_artifact(artifact)

    print("✅ W&B run finished. Check your dashboard.")
    wandb.finish()

if __name__ == "__main__":
    main()