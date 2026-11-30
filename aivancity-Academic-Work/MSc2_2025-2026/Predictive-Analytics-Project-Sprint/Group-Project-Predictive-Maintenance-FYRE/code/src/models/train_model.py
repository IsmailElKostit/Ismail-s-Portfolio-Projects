"""
Module pour l'entraînement des modèles de prédiction de défaillance industrielle.
Version robuste: gère les colonnes texte/dates automatiquement.

NOTE (rapport):
- 4 modèles ont été testés: Random Forest, Gradient Boosting, Logistic Regression, SVM.
- Modèle retenu dans la version finale (ce script): Random Forest.
"""

import os
import pickle
import logging
from datetime import datetime

import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
# from sklearn.ensemble import GradientBoostingClassifier          # (testé) commenté
# from sklearn.linear_model import LogisticRegression              # (testé) commenté
# from sklearn.svm import SVC                                      # (testé) commenté

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    accuracy_score
)

# ---------------- LOGGING ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("train_model")


class ModelTrainer:
    """Classe pour entraîner différents modèles de machine learning."""

    def __init__(self, data_path, models_dir="models", test_size=0.2, random_state=42, use_gpu=False):
        self.data_path = data_path
        self.models_dir = models_dir
        self.test_size = test_size
        self.random_state = random_state

        os.makedirs(models_dir, exist_ok=True)

        # GPU: on le désactive pour éviter les erreurs environnement
        self.use_gpu = False

        # ✅ Modèle FINAL retenu (actif)
        self.models = {
            "random_forest": {
                "model": RandomForestClassifier(
                    random_state=random_state,
                    class_weight="balanced",
                    n_jobs=-1
                ),
                "params": {
                    "n_estimators": [200],
                    "max_depth": [None, 20],
                    "min_samples_split": [2, 5],
                    "min_samples_leaf": [1, 2],
                },
            },
        }

        # ---------------------------------------------------------------------
        # ✅ Modèles testés (gardés comme COMMENTAIRES pour le rapport)
        # ---------------------------------------------------------------------
        # self.models.update({
        #     "gradient_boosting": {
        #         "model": GradientBoostingClassifier(random_state=random_state),
        #         "params": {
        #             "n_estimators": [100, 200],
        #             "learning_rate": [0.05, 0.1],
        #             "max_depth": [3],
        #         },
        #     },
        #     "logistic_regression": {
        #         "model": LogisticRegression(max_iter=2000),
        #         "params": {
        #             "C": [0.1, 1.0, 10.0],
        #             "solver": ["lbfgs"],
        #         },
        #     },
        #     "svm": {
        #         "model": SVC(probability=True, random_state=random_state),
        #         "params": {
        #             "C": [1.0, 2.0],
        #             "kernel": ["rbf", "linear"],
        #         },
        #     },
        # })
        #
        # Résultat tests: RF et GB très performants; LR baseline; SVM coûteux (lent).
        # Modèle retenu: Random Forest.
        # ---------------------------------------------------------------------

    # ---------------- DATA ----------------
    def load_data(self):
        logger.info(f"Chargement des données depuis: {self.data_path}")
        data = pd.read_csv(self.data_path)
        logger.info(f"Données chargées: shape={data.shape}")
        return data

    def _make_features_numeric(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        Convertit toutes les colonnes non numériques en numériques:
        - dates/timestamp -> timestamp en secondes
        - textes -> codes catégorie
        """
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

    def prepare_train_test_data(self, data, target_column="failure_within_24h"):
        logger.info("Préparation train/test...")

        # cible: si pas trouvée, on prend dernière colonne
        if target_column not in data.columns:
            logger.warning(f"Colonne cible '{target_column}' introuvable -> on prend la dernière colonne")
            target_column = data.columns[-1]

        X = data.drop(columns=[target_column])
        y = data[target_column]

        # y en numérique si possible
        if y.dtype == "object":
            try:
                y = pd.to_numeric(y)
            except Exception:
                y = y.astype("category").cat.codes

        # ✅ conversion features -> numérique
        X = self._make_features_numeric(X)

        # distribution
        try:
            dist = pd.Series(y).value_counts(normalize=True).to_dict()
            logger.info(f"Distribution classes: {dist}")
        except Exception:
            pass

        # stratify si possible
        stratify = y if len(pd.unique(y)) >= 2 else None

        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=stratify
        )

        logger.info(f"Train: {X_train.shape} | Test: {X_test.shape}")
        return X_train, X_test, y_train, y_test, target_column

    # ---------------- TRAIN ----------------
    def train_models(self, X_train, y_train, models_to_train=None, cv=5):
        # ✅ forcer Random Forest uniquement (version finale)
        models_to_train = ["random_forest"]

        trained_models = {}

        for model_name in models_to_train:
            if model_name not in self.models:
                logger.warning(f"Modèle inconnu: {model_name} -> ignoré")
                continue

            logger.info(f"Entraînement: {model_name}")
            model_info = self.models[model_name]

            grid_search = GridSearchCV(
                estimator=model_info["model"],
                param_grid=model_info["params"],
                cv=cv,
                scoring="roc_auc",
                n_jobs=-1,
                verbose=1
            )

            try:
                grid_search.fit(X_train, y_train)
                trained_models[model_name] = {
                    "model": grid_search.best_estimator_,
                    "params": grid_search.best_params_,
                    "cv_score": float(grid_search.best_score_),
                }
                logger.info(f"Best params {model_name}: {grid_search.best_params_}")
                logger.info(f"Best CV AUC {model_name}: {grid_search.best_score_:.4f}")
            except Exception as e:
                logger.error(f"Erreur entraînement {model_name}: {e}")

        return trained_models

    # ---------------- EVAL ----------------
    def evaluate_models(self, trained_models, X_test, y_test):
        evaluation_results = {}

        for model_name, info in trained_models.items():
            model = info["model"]
            logger.info(f"Évaluation: {model_name}")

            y_pred = model.predict(X_test)
            if hasattr(model, "predict_proba"):
                y_proba = model.predict_proba(X_test)[:, 1]
            else:
                y_proba = np.array(y_pred, dtype=float)

            acc = float(accuracy_score(y_test, y_pred))
            cm = confusion_matrix(y_test, y_pred).tolist()
            report = classification_report(y_test, y_pred, zero_division=0)

            try:
                auc_val = float(roc_auc_score(y_test, y_proba)) if len(np.unique(y_test)) == 2 else None
            except Exception:
                auc_val = None

            logger.info(f"{model_name} | accuracy={acc:.4f} | auc={auc_val if auc_val is not None else 'NA'}")

            evaluation_results[model_name] = {
                "accuracy": acc,
                "auc": auc_val,
                "confusion_matrix": cm,
                "classification_report": report,
            }

        return evaluation_results

    # ---------------- SAVE ----------------
    def save_models(self, trained_models, evaluation_results, features_info=None):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_paths = {}

        for model_name, info in trained_models.items():
            model_path = os.path.join(self.models_dir, f"{model_name}_{timestamp}.pkl")

            payload = {
                "model": info["model"],
                "parameters": info["params"],
                "cv_score": info["cv_score"],
                "evaluation": evaluation_results.get(model_name, {}),
                "features_info": features_info or {},
                "timestamp": timestamp,
                "tested_models": ["random_forest", "gradient_boosting", "logistic_regression", "svm"],
                "selected_model": "random_forest",
            }

            try:
                with open(model_path, "wb") as f:
                    pickle.dump(payload, f)
                model_paths[model_name] = model_path
                logger.info(f"✅ Modèle sauvegardé: {model_path}")
            except Exception as e:
                logger.error(f"Erreur sauvegarde {model_name}: {e}")

        # résumé
        summary_path = os.path.join(self.models_dir, f"training_summary_{timestamp}.pkl")
        try:
            summary = {
                "models": list(trained_models.keys()),
                "evaluation_summary": {
                    k: {"auc": v.get("auc", None), "accuracy": v.get("accuracy", None)}
                    for k, v in evaluation_results.items()
                },
                "timestamp": timestamp,
                "features_info": features_info or {},
                "tested_models": ["random_forest", "gradient_boosting", "logistic_regression", "svm"],
                "selected_model": "random_forest",
            }
            with open(summary_path, "wb") as f:
                pickle.dump(summary, f)
            logger.info(f"✅ Résumé sauvegardé: {summary_path}")
        except Exception as e:
            logger.error(f"Erreur résumé: {e}")

        return model_paths


def train_and_evaluate(
    data_path="data/processed/featured_data.csv",
    target_column="failure_within_24h",
    models_dir="models",
    test_size=0.2,
    random_state=42,
    cv=5
):
    trainer = ModelTrainer(
        data_path=data_path,
        models_dir=models_dir,
        test_size=test_size,
        random_state=random_state,
        use_gpu=False
    )

    data = trainer.load_data()
    X_train, X_test, y_train, y_test, used_target = trainer.prepare_train_test_data(
        data=data,
        target_column=target_column
    )

    trained_models = trainer.train_models(
        X_train=X_train,
        y_train=y_train,
        models_to_train=None,  # ignoré, RF forcé
        cv=cv
    )

    evaluation_results = trainer.evaluate_models(
        trained_models=trained_models,
        X_test=X_test,
        y_test=y_test
    )

    features_info = {
        "feature_names": list(X_train.columns),
        "n_features": int(X_train.shape[1]),
        "target_column_used": used_target,
    }

    model_paths = trainer.save_models(
        trained_models=trained_models,
        evaluation_results=evaluation_results,
        features_info=features_info
    )

    return trained_models, evaluation_results, model_paths


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Entraîner le modèle final (Random Forest)")

    # ✅ FIX: enlever le ',5' qui cassait le script
    parser.add_argument(
        "--data_path",
        type=str,
        default="data/processed/featured_data.csv",
        help="Chemin vers les données prétraitées (défaut: data/processed/featured_data.csv)"
    )

    parser.add_argument("--target_column", type=str, default="failure_within_24h", help="Nom de la colonne cible")
    parser.add_argument("--models_dir", type=str, default="models", help="Répertoire pour sauvegarder les modèles")
    parser.add_argument("--test_size", type=float, default=0.2, help="Proportion des données pour le test")
    parser.add_argument("--random_state", type=int, default=42, help="Graine aléatoire")
    parser.add_argument("--cv", type=int, default=5, help="Nombre de plis CV")

    args = parser.parse_args()

    train_and_evaluate(
        data_path=args.data_path,
        target_column=args.target_column,
        models_dir=args.models_dir,
        test_size=args.test_size,
        random_state=args.random_state,
        cv=args.cv
    )