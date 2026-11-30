"""










The correct way to “run _init_.py”
is to run in terminal this : python -c "from src.models import predict_from_csv; predict_from_csv()"












Package de Prédiction de Risque de Défaillance Industrielle
 
Ce package contient les modules nécessaires pour entraîner, évaluer et

utiliser un modèle de prédiction des risques de défaillance industrielle.
 
Modules:

- train_model.py      -> entraînement + évaluation + sauvegarde

- evaluation.py       -> évaluation + plots

- predict_model.py    -> prédiction sur de nouvelles données (PredictionEngine)

"""
 
from __future__ import annotations
 
from pathlib import Path

import pandas as pd
 
# ✅ Imports relatifs (important pour un package)

from .train_model import train_and_evaluate

from .evaluation import evaluate

from .predict_model import PredictionEngine
 
__all__ = [

    "train_and_evaluate",

    "evaluate",

    "PredictionEngine",

    "predict_from_csv",

]
 
__version__ = "0.1.0"

__project_name__ = "Prédiction de Risque de Défaillance Industrielle"

__author__ = "Classe de Machine Learning"
 
 
def predict_from_csv(

    data_path: str = "data/processed/featured_data.csv",

    models_dir: str = "models",

    output_path: str = "data/processed/predictions.csv",

    threshold: float = 0.5,

    model_prefix: str = "random_forest_",

):

    """

    Helper pratique: charge le dernier modèle (ex: random_forest_*.pkl)

    et génère predictions.csv.
 
    Returns:

        pd.DataFrame: dataframe des prédictions

    """

    data_path = Path(data_path)

    output_path = Path(output_path)
 
    if not data_path.exists():

        raise FileNotFoundError(f"CSV introuvable: {data_path}")
 
    df = pd.read_csv(data_path)
 
    engine = PredictionEngine(models_dir=models_dir)

    model_path = engine.find_latest_model(prefix=model_prefix)

    if model_path is None:

        raise FileNotFoundError(f"Aucun modèle '{model_prefix}*.pkl' trouvé dans {models_dir}")
 
    ok = engine.load_model(model_path)

    if not ok:

        raise RuntimeError(f"Impossible de charger le modèle: {model_path}")
 
    results = engine.predict(df, threshold=threshold)

    if results is None:

        raise RuntimeError("Échec de prédiction")
 
    output_path.parent.mkdir(parents=True, exist_ok=True)

    results.to_csv(output_path, index=False)

    return results
