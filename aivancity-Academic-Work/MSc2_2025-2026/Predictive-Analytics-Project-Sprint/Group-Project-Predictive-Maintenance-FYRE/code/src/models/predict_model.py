"""

Module pour effectuer des prédictions à partir des modèles entraînés

pour la prédiction de risque de défaillance industrielle.

✅ Corrections apportées:

1) Ne charge PLUS training_summary_*.pkl (ce sont des dict de résumé)

2) Charge le dernier vrai modèle (ex: random_forest_YYYYMMDD_HHMMSS.pkl)

3) Si le .pkl contient un dict {"model": estimator, ...} -> extrait estimator

4) Applique le même prétraitement que train_model: conversion colonnes texte/dates -> numériques

"""

import os

import pickle

import logging

from datetime import datetime

import numpy as np

import pandas as pd

# joblib peut charger certains modèles sklearn plus facilement

try:

    import joblib

    _HAS_JOBLIB = True

except Exception:

    joblib = None

    _HAS_JOBLIB = False


# -----------------------------

# Logging

# -----------------------------

logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",

    handlers=[logging.StreamHandler()],

)

logger = logging.getLogger("predict_model")


class PredictionEngine:

    """

    Moteur de prédiction pour la maintenance prédictive.

    Charge un modèle entraîné et génère des prédictions sur de nouvelles données.

    """

    def __init__(self, models_dir="models"):

        self.models_dir = models_dir

        self.model = None

        self.model_info = {}

        self.features_info = {}

    # --------------------------------------------------------

    # 1) Chargement modèle (support dict payload ou modèle brut)

    # --------------------------------------------------------

    def load_model(self, model_path: str) -> bool:

        """

        Charge un modèle entraîné à partir du chemin spécifié.

        Supporte:

        - fichier .pkl contenant un dict {"model": ..., "features_info": ...}

        - fichier .pkl contenant directement un modèle sklearn

        - fichiers sauvés avec joblib

        Returns:

            bool: True si OK

        """

        logger.info(f"Chargement du modèle depuis {model_path}")

        try:

            model_data = None

            # 1) Essai joblib

            if _HAS_JOBLIB:

                try:

                    model_data = joblib.load(model_path)

                except Exception:

                    model_data = None

            # 2) Essai pickle

            if model_data is None:

                with open(model_path, "rb") as f:

                    model_data = pickle.load(f)

            # Cas A: dict payload

            if isinstance(model_data, dict) and "model" in model_data:

                self.model = model_data["model"]

                params = model_data.get("parameters", model_data.get("params", {}))

                self.model_info = {

                    "parameters": params,

                    "cv_score": model_data.get("cv_score", None),

                    "evaluation": model_data.get("evaluation", {}),

                    "timestamp": model_data.get("timestamp", "Unknown"),

                    "selected_model": model_data.get("selected_model", None),

                }

                self.features_info = model_data.get("features_info", {}) or {}

            # Cas B: modèle direct

            else:

                self.model = model_data

                self.model_info = {"timestamp": "Unknown"}

                self.features_info = {}

            # ✅ sécurité: training_summary est un dict sans .predict

            if isinstance(self.model, dict):

                raise ValueError(

                    "Le fichier chargé semble être un résumé (training_summary) et non un estimateur sklearn."

                )

            logger.info(f"Modèle chargé avec succès. Timestamp: {self.model_info.get('timestamp', 'Unknown')}")

            return True

        except Exception as e:

            logger.error(f"Erreur lors du chargement du modèle: {e}")

            return False

    # --------------------------------------------------------

    # 2) Trouver le dernier modèle (IGNORE training_summary)

    # --------------------------------------------------------

    def find_latest_model(self, prefix: str = "random_forest_") -> str | None:

        """

        Trouve le dernier modèle entraîné dans models/

        (ignore training_summary_*.pkl)

        Args:

            prefix: préfixe du modèle à charger (par défaut random_forest_)

        Returns:

            str | None: chemin du modèle

        """

        logger.info(f"Recherche du modèle le plus récent dans {self.models_dir}")

        try:

            if not os.path.isdir(self.models_dir):

                logger.warning(f"Dossier models introuvable: {self.models_dir}")

                return None

            model_files = [

                f for f in os.listdir(self.models_dir)

                if f.endswith(".pkl")

                and not f.startswith("training_summary_")

                and f.startswith(prefix)

            ]

            if not model_files:

                logger.warning(f"Aucun modèle trouvé avec prefix='{prefix}' (hors training_summary_)")

                return None

            # Trier par date de modification (le plus récent)

            model_files.sort(

                key=lambda x: os.path.getmtime(os.path.join(self.models_dir, x)),

                reverse=True,

            )

            latest_model = os.path.join(self.models_dir, model_files[0])

            logger.info(f"Modèle le plus récent: {latest_model}")

            return latest_model

        except Exception as e:

            logger.error(f"Erreur lors de la recherche du modèle le plus récent: {e}")

            return None

    # --------------------------------------------------------

    # 3) Convert features to numeric (comme train_model)

    # --------------------------------------------------------

    def _make_features_numeric(self, df: pd.DataFrame) -> pd.DataFrame:

        """

        Convertit toutes les colonnes non numériques en numériques:

        - dates/timestamp -> timestamp en secondes

        - textes -> codes catégorie

        """

        df = df.copy()

        for col in df.columns:

            # on ne transforme pas equipment_id si tu veux le garder tel quel

            if pd.api.types.is_numeric_dtype(df[col]):

                continue

            parsed = pd.to_datetime(df[col], errors="coerce", format="ISO8601")

            if parsed.notna().mean() >= 0.6:

                df[col] = (parsed.astype("int64") // 10**9).astype("float")

            else:

                df[col] = df[col].astype("category").cat.codes.astype("float")

        df = df.replace([np.inf, -np.inf], np.nan).fillna(0)

        return df

    # --------------------------------------------------------
 
# 4) Preprocess data (align expected/missing/extra) + numeric conversion

    # --------------------------------------------------------

    def preprocess_data(self, data: pd.DataFrame) -> pd.DataFrame | None:

        """

        Prétraite les données pour la prédiction.

        - Convertit d'abord les colonnes en numériques (comme dans train_model)

        - Si features_info contient feature_names -> aligne dessus

        - Sinon -> utilise colonnes du dataset sauf non-features

        - Ajoute features manquantes à 0

        - Ignore les colonnes en trop

        """

        logger.info("Prétraitement des données pour la prédiction")

        if self.model is None:

            logger.error("Modèle non chargé")

            return None

        if not isinstance(data, pd.DataFrame):

            try:

                data = pd.DataFrame(data)

            except Exception as e:

                logger.error(f"Impossible de convertir data en DataFrame: {e}")

                return None

        try:

            # 1) Colonnes attendues (si dispo)

            expected_features = []

            if isinstance(self.features_info, dict):

                expected_features = (

                    self.features_info.get("feature_names", [])

                    or self.features_info.get("expected_features", [])

                    or []

                )

            # 2) Fallback si pas d'infos features

            if not expected_features:

                logger.warning("Informations sur les caractéristiques manquantes -> fallback sur colonnes du dataset")

                non_feature_cols = {"equipment_id", "timestamp", "failure_within_24h", "time_to_failure"}

                expected_features = [c for c in data.columns if c not in non_feature_cols]

            # 3) Convertir uniquement les features (pas nécessairement equipment_id)

            # On garde d'abord une copie brute

            raw = data.copy()

            # On isole features candidates

            feat_df = raw.copy()

            # On ajoute les missing features avant conversion (pour qu'elles soient bien numeric)

            missing_features = [f for f in expected_features if f not in feat_df.columns]

            if missing_features:

                logger.warning(f"Caractéristiques manquantes: {missing_features}")

                for feature in missing_features:

                    feat_df[feature] = 0

            # Extra features

            extra_features = [c for c in feat_df.columns if c not in expected_features]

            if extra_features:

                logger.warning(f"Caractéristiques supplémentaires ignorées: {extra_features}")

            # 4) Sélection bon ordre

            X = feat_df[expected_features].copy()

            # 5) Conversion en numérique (comme training)

            X = self._make_features_numeric(X)

            logger.info(f"Données prétraitées: {X.shape[0]} échantillons, {X.shape[1]} caractéristiques")

            return X

        except Exception as e:

            logger.error(f"Erreur lors du prétraitement des données: {e}")

            return None

    # --------------------------------------------------------

    # 5) Predict

    # --------------------------------------------------------

    def predict(self, data: pd.DataFrame, threshold: float = 0.5) -> pd.DataFrame | None:

        """

        Effectue des prédictions sur les nouvelles données.

        Returns:

            DataFrame avec failure_probability, predicted_failure, risk_level, prediction_timestamp

        """

        if self.model is None:

            logger.error("Modèle non chargé")

            return None

        try:

            # Garder equipment_id si présent

            has_equipment_id = isinstance(data, pd.DataFrame) and ("equipment_id" in data.columns)

            equipment_ids = data["equipment_id"].copy() if has_equipment_id else None

            # Prétraiter

            X = self.preprocess_data(data)

            if X is None or X.empty:

                logger.error("Données prétraitées vides")

                return None

            # Probabilités si possible

            if hasattr(self.model, "predict_proba"):

                y_pred_proba = self.model.predict_proba(X)[:, 1]

            else:

                y_pred = self.model.predict(X)

                y_pred_proba = np.array(y_pred, dtype=float)

            y_pred = (y_pred_proba >= float(threshold)).astype(int)

            results = pd.DataFrame(

                {

                    "failure_probability": y_pred_proba,

                    "predicted_failure": y_pred,

                }

            )

            if has_equipment_id:

                results.insert(0, "equipment_id", equipment_ids.values)

            results["risk_level"] = self.calculate_risk_levels(results["failure_probability"], levels=5)

            results["prediction_timestamp"] = datetime.now()

            logger.info(f"Prédictions terminées: {results.shape[0]} échantillons")

            return results

        except Exception as e:

            logger.error(f"Erreur lors de la prédiction: {e}")

            return None

    # --------------------------------------------------------

    # 6) Risk levels

    # --------------------------------------------------------

    def calculate_risk_levels(self, probabilities, levels=5):

        probabilities = pd.Series(probabilities).astype(float).clip(0, 1)

        bins = np.linspace(0, 1, levels + 1)

        labels = list(range(1, levels + 1))

        return pd.cut(probabilities, bins=bins, labels=labels, include_lowest=True).astype(int)


# --------------------------------------------------------

# MAIN

# --------------------------------------------------------

if __name__ == "__main__":

    DATA_PATH = "data/processed/featured_data.csv"

    MODELS_DIR = "models"

    OUTPUT_PATH = "data/processed/predictions.csv"

    if not os.path.exists(DATA_PATH):

        print(f"❌ CSV introuvable: {DATA_PATH}")

        print("➡️ Lance ce script depuis la racine du projet (là où il y a data/ et models/).")

        raise SystemExit(1)

    df = pd.read_csv(DATA_PATH)

    engine = PredictionEngine(models_dir=MODELS_DIR)

    # ✅ Important: on charge le dernier random_forest_*.pkl

    model_path = engine.find_latest_model(prefix="random_forest_")

    if model_path is None:

        print("❌ Aucun modèle random_forest_*.pkl trouvé dans models/")

        print("➡️ D’abord lance: python src/models/train_model.py")

        raise SystemExit(1)

    ok = engine.load_model(model_path)

    if not ok:

        print("❌ Échec chargement modèle")

        raise SystemExit(1)

    results = engine.predict(df, threshold=0.5)

    if results is None:

        print("❌ Échec prédiction")

        raise SystemExit(1)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    results.to_csv(OUTPUT_PATH, index=False)

    print("✅ Prédictions terminées")

    print(f"🤖 Modèle : {model_path}")

    print(f"💾 Sortie : {OUTPUT_PATH}")

    print(results.head())
 