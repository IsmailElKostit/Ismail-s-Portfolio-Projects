"""
Module de détection et d'analyse du data drift pour le projet de
prédiction de risque de défaillance industrielle.

Surveille les changements de distributions des données d'entrée.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Dict

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ks_2samp


class DataDriftMonitor:
    """
    Classe pour la détection et l'analyse du data drift.
    """

    def __init__(
        self,
        reference_data: pd.DataFrame,
        drift_threshold: float = 0.05,
        output_dir: str = "drift_reports",
    ):
        self.reference_data = reference_data.copy()
        self.drift_threshold = float(drift_threshold)
        self.output_dir = output_dir

        os.makedirs(output_dir, exist_ok=True)
        self.reference_stats = self._calculate_statistics(self.reference_data)

    def _calculate_statistics(self, data: pd.DataFrame) -> Dict:
        stats: Dict = {}

        for col in data.columns:
            s = data[col]

            # ✅ FIX: bool -> traiter comme catégoriel (évite quantile sur bool)
            if pd.api.types.is_bool_dtype(s):
                vc = s.astype("object").value_counts(normalize=True, dropna=True).to_dict()
                stats[col] = {
                    "value_counts": {str(k): float(v) for k, v in vc.items()},
                    "missing": float(s.isna().mean()),
                    "n_categories": int(s.nunique(dropna=True)),
                }

            elif pd.api.types.is_numeric_dtype(s):
                stats[col] = {
                    "mean": float(s.mean(skipna=True)),
                    "median": float(s.median(skipna=True)),
                    "std": float(s.std(skipna=True)),
                    "min": float(s.min(skipna=True)),
                    "max": float(s.max(skipna=True)),
                    "q1": float(s.quantile(0.25)),
                    "q3": float(s.quantile(0.75)),
                    "missing": float(s.isna().mean()),
                }
            else:
                vc = s.astype("object").value_counts(normalize=True, dropna=True).to_dict()
                stats[col] = {
                    "value_counts": {str(k): float(v) for k, v in vc.items()},
                    "missing": float(s.isna().mean()),
                    "n_categories": int(s.nunique(dropna=True)),
                }

        return stats

    def detect_drift(self, new_data: pd.DataFrame) -> Dict:
        """
        Détecte le drift entre les données de référence et les nouvelles données.
        """
        new_data = new_data.copy()

        drift_report = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sample_size": int(len(new_data)),
            "features": {},
            "drift_percentage": 0.0,
            "overall_drift_detected": False,
        }

        new_stats = self._calculate_statistics(new_data)

        features_with_drift = 0
        compared_features = 0

        for col in self.reference_data.columns:
            if col not in new_data.columns:
                continue

            compared_features += 1
            feature_report = {"drift_detected": False}

            ref_col = self.reference_data[col]
            new_col = new_data[col]

            # Numérique -> KS test (bool exclu)
            if (
                pd.api.types.is_numeric_dtype(ref_col)
                and pd.api.types.is_numeric_dtype(new_col)
                and not pd.api.types.is_bool_dtype(ref_col)
                and not pd.api.types.is_bool_dtype(new_col)
            ):
                ref_values = pd.to_numeric(ref_col, errors="coerce").dropna()
                new_values = pd.to_numeric(new_col, errors="coerce").dropna()

                if len(ref_values) > 0 and len(new_values) > 0:
                    ks_statistic, p_value = ks_2samp(ref_values, new_values)
                    feature_report["ks_statistic"] = float(ks_statistic)
                    feature_report["p_value"] = float(p_value)
                    feature_report["drift_detected"] = bool(p_value < self.drift_threshold)

                    rel_diff = {}
                    for stat_name in ["mean", "median", "std"]:
                        base = self.reference_stats.get(col, {}).get(stat_name, 0.0)
                        cur = new_stats.get(col, {}).get(stat_name, 0.0)
                        if base != 0:
                            rel_diff[stat_name] = float((cur - base) / base)
                        else:
                            rel_diff[stat_name] = float("inf") if cur != 0 else 0.0
                    feature_report["relative_differences"] = rel_diff

            # Catégoriel / bool -> distance euclidienne
            else:
                ref_dist = self.reference_stats.get(col, {}).get("value_counts", {})
                cur_dist = new_stats.get(col, {}).get("value_counts", {})

                all_categories = set(ref_dist.keys()) | set(cur_dist.keys())
                category_diffs = {}
                total = 0.0

                for cat in all_categories:
                    a = float(ref_dist.get(cat, 0.0))
                    b = float(cur_dist.get(cat, 0.0))
                    d = abs(a - b)
                    category_diffs[str(cat)] = float(d)
                    total += d * d

                euclidean_dist = float(np.sqrt(total))
                feature_report["euclidean_distance"] = euclidean_dist
                feature_report["category_differences"] = category_diffs
                feature_report["drift_detected"] = bool(euclidean_dist > 0.2)

            drift_report["features"][col] = feature_report
            if feature_report["drift_detected"]:
                features_with_drift += 1

        drift_report["drift_percentage"] = float(features_with_drift / compared_features) if compared_features else 0.0
        drift_report["overall_drift_detected"] = bool(drift_report["drift_percentage"] > 0.1)

        self._save_report(drift_report)
        return drift_report

    def _save_report(self, report: Dict) -> None:
        timestamp = report["timestamp"].replace(" ", "_").replace(":", "-")
        filename = os.path.join(self.output_dir, f"drift_report_{timestamp}.json")
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)
        print(f"✅ Rapport de drift sauvegardé dans: {filename}")

    def visualize_drift(self, new_data: pd.DataFrame, top_n: int = 5) -> None:
        report = self.detect_drift(new_data)

        drift_features = []
        for feature, r in report["features"].items():
            if r.get("drift_detected"):
                if "p_value" in r:
                    score = 1.0 - float(r["p_value"])
                elif "euclidean_distance" in r:
                    score = float(r["euclidean_distance"])
                else:
                    score = 0.0
                drift_features.append((feature, score))

        drift_features.sort(key=lambda x: x[1], reverse=True)
        top_features = [f for f, _ in drift_features[:top_n]]

        if not top_features:
            print("Aucun drift significatif détecté.")
            return

        fig, axes = plt.subplots(len(top_features), 1, figsize=(12, 4 * len(top_features)))
        if len(top_features) == 1:
            axes = [axes]

        for ax, feature in zip(axes, top_features):
            ref = self.reference_data[feature]
            cur = new_data[feature]

            if (
                pd.api.types.is_numeric_dtype(ref)
                and pd.api.types.is_numeric_dtype(cur)
                and not pd.api.types.is_bool_dtype(ref)
                and not pd.api.types.is_bool_dtype(cur)
            ):
                ax.hist(pd.to_numeric(ref, errors="coerce").dropna(), bins=30, alpha=0.5, label="Référence")
                ax.hist(pd.to_numeric(cur, errors="coerce").dropna(), bins=30, alpha=0.5, label="Nouvelles données")
                pv = report["features"][feature].get("p_value", None)
                title = f"{feature}" + (f" (p-value: {pv:.4f})" if pv is not None else "")
                ax.set_title(title)
            else:
                ref_counts = ref.astype("object").value_counts(normalize=True, dropna=True)
                cur_counts = cur.astype("object").value_counts(normalize=True, dropna=True)
                categories = list(set(ref_counts.index) | set(cur_counts.index))
                if len(categories) > 10:
                    categories = list(set(ref_counts.nlargest(10).index) | set(cur_counts.nlargest(10).index))

                ref_vals = [float(ref_counts.get(cat, 0.0)) for cat in categories]
                cur_vals = [float(cur_counts.get(cat, 0.0)) for cat in categories]

                x = np.arange(len(categories))
                width = 0.35
                ax.bar(x - width / 2, ref_vals, width, label="Référence")
                ax.bar(x + width / 2, cur_vals, width, label="Nouvelles données")
                ax.set_xticks(x)
                ax.set_xticklabels([str(c) for c in categories], rotation=45, ha="right")

                dist = report["features"][feature].get("euclidean_distance", None)
                title = f"{feature}" + (f" (dist: {dist:.4f})" if dist is not None else "")
                ax.set_title(title)

            ax.legend()
            ax.grid(True, linestyle="--", alpha=0.5)

        plt.tight_layout()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.output_dir, f"drift_visualization_{ts}.png")
        plt.savefig(path)
        print(f"✅ Visualisation sauvegardée dans: {path}")
        plt.show()


def compare_datasets(reference_data: pd.DataFrame, current_data: pd.DataFrame, threshold: float = 0.05, output_dir: str = "drift_reports") -> Dict:
    monitor = DataDriftMonitor(reference_data, drift_threshold=threshold, output_dir=output_dir)
    return monitor.detect_drift(current_data)


def generate_drift_report(reference_data: pd.DataFrame, current_data: pd.DataFrame, visualize: bool = True, top_features: int = 5, output_dir: str = "drift_reports") -> Dict:
    monitor = DataDriftMonitor(reference_data, output_dir=output_dir)
    report = monitor.detect_drift(current_data)
    if visualize:
        monitor.visualize_drift(current_data, top_n=top_features)
    return report


# ✅ MAIN: runnable output
if __name__ == "__main__":
    from sklearn.model_selection import train_test_split

    DATA_PATH = "data/processed/featured_data.csv"
    TARGET = "failure_within_24h"
    OUT_DIR = "reports/monitoring/drift"

    if not os.path.exists(DATA_PATH):
        raise SystemExit(f"❌ Dataset introuvable: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    if TARGET not in df.columns:
        TARGET = df.columns[-1]
        print(f"⚠️ target fallback => {TARGET}")

    # drift sur les FEATURES seulement (pas la cible)
    X = df.drop(columns=[TARGET])
    y = df[TARGET]
    stratify = y if len(np.unique(y)) >= 2 else None

    X_ref, X_cur, _, _ = train_test_split(X, y, test_size=0.2, random_state=42, stratify=stratify)

    monitor = DataDriftMonitor(reference_data=X_ref, drift_threshold=0.05, output_dir=OUT_DIR)
    report = monitor.detect_drift(X_cur)
    print(f"✅ Drift terminé. Drift% = {report['drift_percentage']:.2%}")