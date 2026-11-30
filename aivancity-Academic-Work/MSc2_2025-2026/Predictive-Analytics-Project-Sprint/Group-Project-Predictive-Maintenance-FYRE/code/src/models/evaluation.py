"""
Evaluation script for industrial failure prediction models.
 
- Loads the latest *trained model* file (e.g., models/random_forest_YYYYMMDD_HHMMSS.pkl)
  and NOT the training_summary_*.pkl.
- Handles models saved as a dict payload: {"model": estimator, ...}
- Applies the same "make features numeric" logic as training (timestamps -> seconds, text -> category codes)
- Generates metrics + confusion matrix + ROC + PR curves under reports/evaluation/
"""
 
import os
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
 
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report,
    roc_auc_score, roc_curve, precision_recall_curve,
    average_precision_score, auc
)
 
# seaborn optional
try:
    import seaborn as sns
    HAS_SNS = True
except Exception:
    HAS_SNS = False
 
 
# -----------------------
# Utils paths / loading
# -----------------------
def find_latest_model(models_dir="models", prefix="random_forest_"):
    """
    Return latest model pkl in models/ matching prefix, e.g. random_forest_*.pkl
    (Avoid training_summary_*.pkl)
    """
    if not os.path.isdir(models_dir):
        return None
 
    candidates = [
        f for f in os.listdir(models_dir)
        if f.lower().endswith(".pkl") and f.startswith(prefix)
    ]
    if not candidates:
        return None
 
    candidates.sort()
    return os.path.join(models_dir, candidates[-1])
 
 
def load_payload_any(model_path):
    """Load pkl saved with joblib or pickle; return payload object."""
    # Try joblib first (common), fallback to pickle
    try:
        import joblib
        return joblib.load(model_path)
    except Exception:
        with open(model_path, "rb") as f:
            return pickle.load(f)
 
 
def load_model_estimator(model_path):
    """
    Load a model file and return the sklearn estimator.
    If file contains dict payload {"model": estimator, ...} -> returns payload["model"].
    """
    payload = load_payload_any(model_path)
 
    if isinstance(payload, dict) and "model" in payload:
        return payload["model"]
 
    # Sometimes people save estimator directly
    return payload
 
 
def load_csv_data(data_path):
    try:
        return pd.read_csv(data_path)
    except Exception as e:
        print(f"❌ Erreur chargement CSV: {e}")
        return None
 
 
def get_target_column(df, preferred="failure_within_24h"):
    """
    Find target column:
    - if preferred exists => use it
    - else => last column
    """
    if preferred in df.columns:
        return preferred
    return df.columns[-1]
 
 
# -----------------------
# Feature conversion (match training)
# -----------------------
def make_features_numeric(df: pd.DataFrame, target_col: str) -> pd.DataFrame:
    """
    Convert all non-numeric feature columns to numeric:
    - datetime-like -> timestamp seconds
    - text -> category codes
    """
    df = df.copy()
 
    for col in df.columns:
        if col == target_col:
            continue
 
        if pd.api.types.is_numeric_dtype(df[col]):
            continue
 
        parsed = pd.to_datetime(df[col], errors="coerce", format="ISO8601")
        if parsed.notna().mean() >= 0.6:
            df[col] = (parsed.astype("int64") // 10**9).astype("float")
        else:
            df[col] = df[col].astype("category").cat.codes.astype("float")
 
    df = df.replace([np.inf, -np.inf], np.nan).fillna(0)
    return df
 
 
def split_data(df, target_col, test_size=0.2, random_state=42):
    X = df.drop(columns=[target_col])
    y = df[target_col]
 
    # Ensure y numeric if possible
    if y.dtype == "object":
        try:
            y = pd.to_numeric(y)
        except Exception:
            y = y.astype("category").cat.codes
 
    stratify = y if len(pd.unique(y)) >= 2 else None
 
    return train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify
    )
 
 
def safe_predict_proba(model, X):
    if hasattr(model, "predict_proba"):
        return model.predict_proba(X)
    return None
 
 
# -----------------------
# Metrics + plots
# -----------------------
def plot_confusion(y_true, y_pred, save_path=None):
    cm = confusion_matrix(y_true, y_pred)
 
    plt.figure(figsize=(7, 5))
    if HAS_SNS:
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
    else:
        plt.imshow(cm)
        plt.colorbar()
        for (i, j), v in np.ndenumerate(cm):
            plt.text(j, i, str(v), ha="center", va="center")
 
    plt.title("Matrice de confusion")
    plt.xlabel("Prédiction")
    plt.ylabel("Vrai")
    plt.tight_layout()
 
    if save_path:
        plt.savefig(save_path)
        print(f"💾 Confusion matrix sauvegardée: {save_path}")
 
    plt.show()
 
 
def plot_roc(y_true, prob_pos, save_path=None):
    fpr, tpr, _ = roc_curve(y_true, prob_pos)
    roc_auc = auc(fpr, tpr)
 
    plt.figure(figsize=(7, 5))
    plt.plot(fpr, tpr, label=f"AUC={roc_auc:.3f}")
    plt.plot([0, 1], [0, 1], linestyle="--")
    plt.title("ROC Curve")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
 
    if save_path:
        plt.savefig(save_path)
        print(f"💾 ROC sauvegardée: {save_path}")
 
    plt.show()
 
 
def plot_pr(y_true, prob_pos, save_path=None):
    precision, recall, _ = precision_recall_curve(y_true, prob_pos)
    ap = average_precision_score(y_true, prob_pos)
 
    plt.figure(figsize=(7, 5))
    plt.plot(recall, precision, label=f"AP={ap:.3f}")
    plt.title("Precision-Recall Curve")
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
 
    if save_path:
        plt.savefig(save_path)
        print(f"💾 PR Curve sauvegardée: {save_path}")
 
    plt.show()
 
 
def evaluate(model, X_test, y_test, output_dir="reports/evaluation"):
    os.makedirs(output_dir, exist_ok=True)
 
    y_pred = model.predict(X_test)
    proba = safe_predict_proba(model, X_test)
 
    # base metrics
    acc = accuracy_score(y_test, y_pred)
 
    # for binary: use "binary" otherwise fallback to "weighted"
    avg = "binary" if len(np.unique(y_test)) == 2 else "weighted"
    prec = precision_score(y_test, y_pred, average=avg, zero_division=0)
    rec = recall_score(y_test, y_pred, average=avg, zero_division=0)
    f1 = f1_score(y_test, y_pred, average=avg, zero_division=0)
 
    print("\n===== METRICS =====")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1       : {f1:.4f}")
 
    print("\n===== CLASSIFICATION REPORT =====")
    print(classification_report(y_test, y_pred, zero_division=0))
 
    # confusion matrix
    plot_confusion(y_test, y_pred, save_path=os.path.join(output_dir, "confusion_matrix.png"))
 
    # ROC/PR if binary + proba exists
    if proba is not None and len(np.unique(y_test)) == 2:
        prob_pos = proba[:, 1] if proba.ndim > 1 else proba
 
        try:
            auc_score = roc_auc_score(y_test, prob_pos)
            ap_score = average_precision_score(y_test, prob_pos)
            print(f"AUC ROC  : {auc_score:.4f}")
            print(f"AvgPrec  : {ap_score:.4f}")
        except Exception as e:
            print(f"⚠️ AUC/AP non calculés: {e}")
 
        plot_roc(y_test, prob_pos, save_path=os.path.join(output_dir, "roc_curve.png"))
        plot_pr(y_test, prob_pos, save_path=os.path.join(output_dir, "pr_curve.png"))
 
    print(f"\n✅ Evaluation terminée. Rapport images dans: {output_dir}")
 
 
# -----------------------
# MAIN
# -----------------------
if __name__ == "__main__":
    # Dataset path (run from project root)
    data_path = "data/processed/featured_data.csv"
 
    # Load latest random_forest model
    model_path = find_latest_model("models", prefix="random_forest_")
 
    if not os.path.exists(data_path):
        print(f"❌ Fichier introuvable: {data_path}")
        print("➡️ Vérifie que tu lances le script depuis la racine du projet.")
        raise SystemExit(1)
 
    if model_path is None:
        print("❌ Aucun modèle random_forest_*.pkl trouvé dans le dossier models/")
        raise SystemExit(1)
 
    print(f"📄 Dataset : {data_path}")
    print(f"🤖 Modèle  : {model_path}")
 
    df = load_csv_data(data_path)
    if df is None or df.empty:
        print("❌ CSV vide ou non chargé")
        raise SystemExit(1)
 
    target_col = get_target_column(df, preferred="failure_within_24h")
    print(f"🎯 Colonne cible utilisée: {target_col}")
 
    # Match training preprocessing
    df = make_features_numeric(df, target_col)
 
    X_train, X_test, y_train, y_test = split_data(df, target_col, test_size=0.2)
 
    model = load_model_estimator(model_path)
    if model is None:
        raise SystemExit(1)
 
    evaluate(model, X_test, y_test, output_dir="reports/evaluation")