"""
Module de suivi des performances pour le projet de prédiction de risque de défaillance industrielle.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Dict, Optional

import numpy as np
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix,
    mean_squared_error, mean_absolute_error, r2_score
)


class ModelPerformanceTracker:
    def __init__(
        self,
        model_name: str,
        model_version: str,
        is_classification: bool = True,
        baseline_metrics: Optional[Dict] = None,
        output_dir: str = "performance_reports",
        alert_threshold: float = 0.1,
    ):
        self.model_name = model_name
        self.model_version = model_version
        self.is_classification = is_classification
        self.baseline_metrics = baseline_metrics
        self.output_dir = output_dir
        self.alert_threshold = float(alert_threshold)

        os.makedirs(output_dir, exist_ok=True)
        self.metrics_history = []
        self._load_history()

    def _history_path(self) -> str:
        return os.path.join(self.output_dir, f"{self.model_name}_{self.model_version}_history.json")

    def _load_history(self) -> None:
        path = self._history_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.metrics_history = json.load(f)
                print(f"Historique chargé: {len(self.metrics_history)} entrées.")
            except Exception as e:
                print(f"Erreur chargement historique: {e}")

    def _save_history(self) -> None:
        path = self._history_path()
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.metrics_history, f, indent=4, ensure_ascii=False)
            print(f"Historique sauvegardé: {path}")
        except Exception as e:
            print(f"Erreur sauvegarde historique: {e}")

    def _calculate_classification_metrics(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_prob: Optional[np.ndarray] = None,
    ) -> Dict:
        metrics = {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred, average="binary" if len(np.unique(y_true)) == 2 else "weighted", zero_division=0)),
            "recall": float(recall_score(y_true, y_pred, average="binary" if len(np.unique(y_true)) == 2 else "weighted", zero_division=0)),
            "f1": float(f1_score(y_true, y_pred, average="binary" if len(np.unique(y_true)) == 2 else "weighted", zero_division=0)),
        }

        # AUC ROC (binaire)
        if y_prob is not None and len(np.unique(y_true)) == 2:
            if hasattr(y_prob, "ndim") and y_prob.ndim > 1 and y_prob.shape[1] > 1:
                proba_pos = y_prob[:, 1]
            else:
                proba_pos = y_prob
            metrics["auc_roc"] = float(roc_auc_score(y_true, proba_pos))

        cm = confusion_matrix(y_true, y_pred)
        metrics["confusion_matrix"] = cm.tolist()
        return metrics

    def _calculate_regression_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
        mse = float(mean_squared_error(y_true, y_pred))
        return {
            "mse": mse,
            "rmse": float(np.sqrt(mse)),
            "mae": float(mean_absolute_error(y_true, y_pred)),
            "r2": float(r2_score(y_true, y_pred)),
        }

    def track_performance(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_prob: Optional[np.ndarray] = None,
        dataset_name: str = "validation",
        custom_metrics: Optional[Dict] = None,
    ) -> Dict:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.is_classification:
            metrics = self._calculate_classification_metrics(y_true, y_pred, y_prob)
        else:
            metrics = self._calculate_regression_metrics(y_true, y_pred)

        if custom_metrics:
            metrics.update(custom_metrics)

        report = {
            "timestamp": timestamp,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "dataset": dataset_name,
            "sample_size": int(len(y_true)),
            "metrics": metrics,
        }

        if self.baseline_metrics:
            report["degradation"] = self._check_degradation(metrics)

        self.metrics_history.append(report)
        self._save_history()

        file_path = os.path.join(
            self.output_dir,
            f"{self.model_name}_{self.model_version}_{dataset_name}_{timestamp.replace(' ', '_').replace(':','-')}.json",
        )
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)

        return report

    def _check_degradation(self, current_metrics: Dict) -> Dict:
        degradation_report = {"has_degradation": False, "metrics_diff": {}}

        for metric, baseline_value in self.baseline_metrics.items():
            if metric not in current_metrics or metric == "confusion_matrix":
                continue

            cur = current_metrics[metric]

            # Pour les erreurs, plus bas = mieux
            if metric in ["mse", "rmse", "mae"]:
                diff = float(baseline_value - cur)
                rel = diff / baseline_value if baseline_value else float("inf")
                degraded = diff < 0 and abs(rel) > self.alert_threshold
            else:
                diff = float(cur - baseline_value)
                rel = diff / baseline_value if baseline_value else float("inf")
                degraded = diff < 0 and abs(rel) > self.alert_threshold

            degradation_report["metrics_diff"][metric] = {
                "baseline": float(baseline_value),
                "current": float(cur),
                "difference": diff,
                "relative_difference": float(rel),
                "degraded": bool(degraded),
            }

            if degraded:
                degradation_report["has_degradation"] = True

        return degradation_report

    def compare_with_baseline(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_prob: Optional[np.ndarray] = None,
    ) -> Dict:
        if self.is_classification:
            current_metrics = self._calculate_classification_metrics(y_true, y_pred, y_prob)
        else:
            current_metrics = self._calculate_regression_metrics(y_true, y_pred)

        if not self.baseline_metrics:
            return {"current_metrics": current_metrics, "comparison": "Pas de baseline disponible"}

        comparison = self._check_degradation(current_metrics)

        report = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "model_name": self.model_name,
            "model_version": self.model_version,
            "sample_size": int(len(y_true)),
            "current_metrics": current_metrics,
            "comparison": comparison,
        }

        ts = report["timestamp"].replace(" ", "_").replace(":", "-")
        report_file = os.path.join(self.output_dir, f"{self.model_name}_{self.model_version}_comparison_{ts}.json")
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)

        return report

    def set_baseline(
        self,
        metrics: Optional[Dict] = None,
        y_true: Optional[np.ndarray] = None,
        y_pred: Optional[np.ndarray] = None,
        y_prob: Optional[np.ndarray] = None,
    ) -> None:
        if metrics is not None:
            self.baseline_metrics = metrics
            return

        if y_true is not None and y_pred is not None:
            if self.is_classification:
                self.baseline_metrics = self._calculate_classification_metrics(y_true, y_pred, y_prob)
            else:
                self.baseline_metrics = self._calculate_regression_metrics(y_true, y_pred)

    def visualize_performance_trend(self, metric_name: str = "f1") -> None:
        if not self.metrics_history:
            print("Pas d'historique disponible.")
            return

        timestamps = []
        values = []

        for entry in self.metrics_history:
            m = entry.get("metrics", {})
            if metric_name in m:
                timestamps.append(datetime.strptime(entry["timestamp"], "%Y-%m-%d %H:%M:%S"))
                values.append(m[metric_name])

        if not timestamps:
            print(f"Métrique '{metric_name}' absente de l'historique.")
            return

        plt.figure(figsize=(12, 6))
        plt.plot(timestamps, values, marker="o")
        if self.baseline_metrics and metric_name in self.baseline_metrics:
            plt.axhline(y=self.baseline_metrics[metric_name], linestyle="--", label="baseline")
            plt.legend()

        plt.title(f"Trend {metric_name} - {self.model_name} v{self.model_version}")
        plt.xlabel("Date")
        plt.ylabel(metric_name)
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.xticks(rotation=45)
        plt.tight_layout()

        fig_path = os.path.join(self.output_dir, f"{self.model_name}_{self.model_version}_{metric_name}_trend.png")
        plt.savefig(fig_path)
        print(f"Figure sauvegardée: {fig_path}")
        plt.show()

if __name__ == "__main__":
    import pickle
    import pandas as pd
    import numpy as np
    from sklearn.model_selection import train_test_split
 
    DATA_PATH = "data/processed/featured_data.csv"
    TARGET = "failure_within_24h"
    MODELS_DIR = "models"
 
    # --- helpers ---
    def find_latest_model(models_dir="models", prefix="random_forest_"):
        files = [f for f in os.listdir(models_dir) if f.endswith(".pkl") and f.startswith(prefix)]
        files = [f for f in files if not f.startswith("training_summary_")]
        if not files:
            raise FileNotFoundError("Aucun modèle random_forest_*.pkl trouvé.")
        files.sort()
        return os.path.join(models_dir, files[-1])
 
    def load_payload(path):
        try:
            import joblib
            return joblib.load(path)
        except Exception:
            with open(path, "rb") as f:
                return pickle.load(f)
 
    def make_features_numeric(df, target_col):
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
        return df.replace([np.inf, -np.inf], np.nan).fillna(0)
 
    # --- load data ---
    if not os.path.exists(DATA_PATH):
        raise SystemExit(f"❌ Dataset introuvable: {DATA_PATH}")
 
    df = pd.read_csv(DATA_PATH)
    if TARGET not in df.columns:
        TARGET = df.columns[-1]
        print(f"⚠️ target fallback => {TARGET}")
 
    df = make_features_numeric(df, TARGET)
 
    X = df.drop(columns=[TARGET])
    y = df[TARGET]
    stratify = y if len(np.unique(y)) >= 2 else None
 
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )
 
    # --- load model ---
    model_path = find_latest_model(MODELS_DIR, prefix="random_forest_")
    payload = load_payload(model_path)
    model = payload["model"] if isinstance(payload, dict) and "model" in payload else payload
    version = payload.get("timestamp", "unknown") if isinstance(payload, dict) else "unknown"
 
    # --- predict ---
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test) if hasattr(model, "predict_proba") else None
 
    # --- track ---
    tracker = ModelPerformanceTracker(
        model_name="random_forest",
        model_version=version,
        is_classification=True,
        baseline_metrics=None,
        output_dir="reports/monitoring/performance",
        alert_threshold=0.1,
    )
 
    report = tracker.track_performance(
        y_true=np.array(y_test),
        y_pred=np.array(y_pred),
        y_prob=np.array(y_prob) if y_prob is not None else None,
        dataset_name="test",
    )
 
    print("✅ Performance tracking OK. Report saved in reports/monitoring/performance/")