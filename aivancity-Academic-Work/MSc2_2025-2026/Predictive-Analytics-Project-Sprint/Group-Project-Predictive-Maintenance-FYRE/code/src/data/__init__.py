"""
Module de traitement de données pour la prédiction de risque de défaillance industrielle.
 
Pipeline:
- extract_data: extrait les CSV bruts et écrit dans data/processed/extracted_data
- clean_data: nettoie les données brutes (lit data/raw) et écrit data/processed/sensor_clean.csv + failure_clean.csv
- augment_data: enrichit les données nettoyées (lit data/processed/sensor_clean.csv + failure_clean.csv)
               et écrit data/processed/augmented_sensor_data.csv
 
Utilisation typique:
    from predictive_maintenance.data import process_data
    df = process_data(sensor_file_path="...", failure_file_path="...", output_dir="...")
"""
 
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd  # used for loading cached outputs if needed
 
# ✅ Imports robustes (package ou exécution directe)
try:
    from .extract import extract_data
    from .clean import clean_data
    from .augment import augment_data
except ImportError:
    from extract import extract_data
    from clean import clean_data
    from augment import augment_data
 
# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("predictive_maintenance.log"), logging.StreamHandler()],
)
logger = logging.getLogger("predictive_maintenance")
 
__all__ = ["extract_data", "clean_data", "augment_data", "process_data"]
__version__ = "0.1.0"
 
 
def process_data(
    sensor_file_path: str = None,
    failure_file_path: str = None,
    output_dir: str = None,
    skip_existing: bool = False,
    verbose: bool = True,
):
    """
    Exécute le pipeline complet: extraction -> nettoyage -> augmentation.
 
    IMPORTANT:
    - clean_data() et augment_data() dans ton projet ne prennent PAS d'arguments
      et gèrent elles-mêmes les chemins (data/raw et data/processed).
    - extract_data() peut prendre les chemins d'entrée/sortie.
 
    Returns:
        pd.DataFrame: dataframe final augmenté
    """
    start_time = datetime.now()
 
    # Racine projet (src/data/__init__.py -> src/data -> src -> project_root)
    project_root = Path(__file__).resolve().parents[2]
 
    # Dossiers
    processed_dir = Path(output_dir) if output_dir else (project_root / "data" / "processed")
    extracted_dir = processed_dir / "extracted_data"
 
    processed_dir.mkdir(parents=True, exist_ok=True)
    extracted_dir.mkdir(parents=True, exist_ok=True)
 
    # ---------- 1) EXTRACTION ----------
    sensor_parquet = extracted_dir / "sensor_data.parquet"
    sensor_csv = extracted_dir / "sensor_data.csv"
    failure_csv = extracted_dir / "failure_data.csv"
 
    if skip_existing and (sensor_parquet.exists() or sensor_csv.exists()):
        logger.info("Données extraites déjà présentes, étape extraction ignorée (skip_existing=True).")
    else:
        logger.info("Début de l'extraction des données")
        extract_data(
            sensor_file_path=sensor_file_path,
            failure_file_path=failure_file_path,
            output_dir=str(extracted_dir),
        )
        logger.info("Extraction terminée")
 
    # ---------- 2) NETTOYAGE ----------
    # clean_data() lit directement data/raw et écrit dans data/processed/
    clean_sensor_csv = processed_dir / "sensor_clean.csv"
    clean_failure_csv = processed_dir / "failure_clean.csv"
 
    if skip_existing and clean_sensor_csv.exists() and clean_failure_csv.exists():
        logger.info("Données nettoyées déjà présentes, étape nettoyage ignorée (skip_existing=True).")
        sensor_clean_df = pd.read_csv(clean_sensor_csv)
        failure_clean_df = pd.read_csv(clean_failure_csv)
    else:
        logger.info("Début du nettoyage des données")
        sensor_clean_df, failure_clean_df = clean_data()
        logger.info("Nettoyage terminé")
 
    # ---------- 3) AUGMENTATION ----------
    augmented_csv = processed_dir / "augmented_sensor_data.csv"
 
    if skip_existing and augmented_csv.exists():
        logger.info("Données augmentées déjà présentes, chargement depuis le fichier existant.")
        augmented_df = pd.read_csv(augmented_csv)
    else:
        logger.info("Début de l'augmentation des données")
        augmented_df = augment_data()
        logger.info("Augmentation terminée")
 
    elapsed_time = datetime.now() - start_time
    logger.info(f"Traitement des données terminé en {elapsed_time}")
 
    if verbose:
        try:
            sensor_clean_rows = sensor_clean_df.shape[0] if sensor_clean_df is not None else "N/A"
            failure_clean_rows = failure_clean_df.shape[0] if failure_clean_df is not None else "N/A"
        except Exception:
            sensor_clean_rows, failure_clean_rows = "N/A", "N/A"
 
        print("\n=== Résumé du traitement des données ===")
        print(f"Chemin processed_dir: {processed_dir}")
        print(f"Capteurs après nettoyage: {sensor_clean_rows}")
        print(f"Défaillances après nettoyage: {failure_clean_rows}")
        print(f"Dataset final (augmenté): {augmented_df.shape[0]} lignes, {augmented_df.shape[1]} colonnes")
        print(f"Temps total: {elapsed_time}")
        print("======================================\n")
 
    return augmented_df
 
 
if __name__ == "__main__":
    # Exécution "script" (pas à l'import)
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
 
    sensor_path = raw_dir / "predictive_maintenance_sensor_data.csv"
    failure_path = raw_dir / "predictive_maintenance_failure_logs.csv"
 
    logger.info(f"DEBUG - Racine projet détectée : {project_root}")
    logger.info(f"DEBUG - Fichier capteurs : {sensor_path}")
 
    df = process_data(
        sensor_file_path=str(sensor_path),
        failure_file_path=str(failure_path),
        output_dir=str(processed_dir),
        skip_existing=False,
        verbose=True,
    )