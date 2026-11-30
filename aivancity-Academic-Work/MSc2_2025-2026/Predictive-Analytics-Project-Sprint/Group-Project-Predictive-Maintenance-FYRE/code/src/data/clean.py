import pandas as pd
import numpy as np
import logging
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime

# --- 1. Configuration du Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("clean_log.log", mode='w'),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("clean")

# --- 2. Fonctions Utilitaires ---

def plot_distribution(df, column, output_path):
    """
    Crée un graphique de distribution pour identifier les anomalies.
    """
    if column not in df.columns:
        logger.warning(f"Colonne {column} absente, impossible de tracer la distribution.")
        return

    plt.figure(figsize=(10, 6))
    sns.histplot(df[column], kde=True)
    plt.title(f"Distribution de {column}")
    plt.tight_layout()
    
    # Création du dossier parent si nécessaire
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    plt.savefig(output_path)
    plt.close()

def detect_outliers(df, column, method="iqr", threshold=3):
    """
    Détecte les valeurs aberrantes (Z-score ou IQR).
    """
    if column not in df.columns:
        return pd.Series(False, index=df.index)

    series = df[column]

    if method == "zscore":
        std = series.std()
        if std == 0 or pd.isna(std):
            return pd.Series(False, index=df.index)
        z_scores = np.abs((series - series.mean()) / std)
        return z_scores > threshold

    elif method == "iqr":
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        return (series < lower_bound) | (series > upper_bound)

    else:
        raise ValueError("Méthode non reconnue. Utilisez 'zscore' ou 'iqr'.")

# --- 3. Fonction Principale ---

def clean_data():
    """
    Nettoie les données brutes et sauvegarde les résultats.
    """
    try:
        # --- A. Gestion Robuste des Chemins ---
        # On repère le fichier actuel et on remonte à la racine du projet
        current_file = Path(__file__).resolve()
        project_root = current_file.parents[2]
        
        logger.info(f"Racine projet détectée : {project_root}")

        raw_dir = project_root / "data" / "raw"
        processed_dir = project_root / "data" / "processed"
        viz_dir = processed_dir / "visualisations"
        
        # Création des dossiers
        processed_dir.mkdir(parents=True, exist_ok=True)
        viz_dir.mkdir(parents=True, exist_ok=True)

        sensor_path = raw_dir / "predictive_maintenance_sensor_data.csv"
        failure_path = raw_dir / "predictive_maintenance_failure_logs.csv"

        # Vérification existence fichiers
        if not sensor_path.exists():
            raise FileNotFoundError(f"Fichier capteurs introuvable : {sensor_path}")
        if not failure_path.exists():
            raise FileNotFoundError(f"Fichier défaillances introuvable : {failure_path}")

        # --- B. Chargement ---
        logger.info(f"Chargement des données capteurs depuis {sensor_path}")
        sensor_df = pd.read_csv(sensor_path)

        logger.info(f"Chargement des données de défaillance depuis {failure_path}")
        failure_df = pd.read_csv(failure_path)

        original_len_sensor = len(sensor_df)
        original_len_failure = len(failure_df)

        # --- C. Nettoyage Capteurs ---
        logger.info("=== Nettoyage des données capteurs ===")

        # 1. Dates
        if "timestamp" in sensor_df.columns:
            sensor_df["timestamp"] = pd.to_datetime(sensor_df["timestamp"])

        # 2. Rapport manquants initial
        missing_values_sensor = sensor_df.isnull().sum()
        logger.info(f"Valeurs manquantes (capteurs):\n{missing_values_sensor}")

        # 3. Traitement NaN / Infini
        sensor_df.replace([np.inf, -np.inf], np.nan, inplace=True)

        # Tri UNIQUE (Optimisation : on ne trie qu'une seule fois)
        if "equipment_id" in sensor_df.columns and "timestamp" in sensor_df.columns:
            sensor_df = sensor_df.sort_values(by=["equipment_id", "timestamp"])

        # Interpolation
        numeric_cols_sensor = sensor_df.select_dtypes(include=[np.number]).columns.tolist()
        if numeric_cols_sensor:
            sensor_df[numeric_cols_sensor] = sensor_df[numeric_cols_sensor].interpolate(
                method="linear", limit_direction="both"
            )

        # Suppression des résidus
        before_dropna = len(sensor_df)
        sensor_df = sensor_df.dropna()
        logger.info(f"Lignes capteurs supprimées pour NaN : {before_dropna - len(sensor_df)}")

        # Doublons
        duplicates_sensor = sensor_df.duplicated().sum()
        logger.info(f"Doublons capteurs : {duplicates_sensor}")
        sensor_df = sensor_df.drop_duplicates()

        # 4. Outliers
        numeric_columns_of_interest = ["temperature", "vibration", "pressure", "current"]
        outliers_summary = {}

        for column in numeric_columns_of_interest:
            if column in sensor_df.columns:
                # Graphique
                plot_path = viz_dir / f"{column}_distribution.png"
                plot_distribution(sensor_df, column, str(plot_path))
                logger.info(f"Distribution sauvegardée : {plot_path}")

                # Détection
                outliers_mask = detect_outliers(sensor_df, column, method="iqr")
                outliers_count = int(outliers_mask.sum())
                outliers_summary[column] = outliers_count
                logger.info(f"Outliers détectés dans {column} : {outliers_count}")

                # Flag
                sensor_df[f"{column}_outlier"] = outliers_mask.astype(int)

        # --- D. Nettoyage Défaillances ---
        logger.info("=== Nettoyage des données de défaillance ===")

        if "failure_timestamp" in failure_df.columns:
            failure_df["failure_timestamp"] = pd.to_datetime(failure_df["failure_timestamp"])

        missing_values_failure = failure_df.isnull().sum()
        logger.info(f"Valeurs manquantes (défaillances):\n{missing_values_failure}")

        # OPTIMISATION : Imputation vectorisée (remplace la boucle for lente)
        for column in ["repair_duration", "repair_cost"]:
            if column in failure_df.columns:
                # 1. Remplir par la médiane du TYPE de panne spécifique
                failure_df[column] = failure_df[column].fillna(
                    failure_df.groupby("failure_type")[column].transform("median")
                )
                # 2. Si encore NaN (ex: nouveau type de panne), remplir par médiane globale
                failure_df[column] = failure_df[column].fillna(failure_df[column].median())

        duplicates_failure = failure_df.duplicated().sum()
        logger.info(f"Doublons défaillances : {duplicates_failure}")
        failure_df = failure_df.drop_duplicates()

        # Vérification cohérence IDs
        invalid_ids_count = 0
        if "equipment_id" in failure_df.columns and "equipment_id" in sensor_df.columns:
            valid_equipment_ids = set(sensor_df["equipment_id"].unique())
            mask_invalid = ~failure_df["equipment_id"].isin(valid_equipment_ids)
            invalid_ids_count = int(mask_invalid.sum())

            if invalid_ids_count > 0:
                logger.warning(f"Défaillances pour équipements inexistants supprimées : {invalid_ids_count}")
                failure_df = failure_df[~mask_invalid]
            else:
                logger.info("Tous les equipment_id des défaillances existent dans les données capteurs.")

        # --- E. Sauvegarde ---
        sensor_clean_csv = processed_dir / "sensor_clean.csv"
        failure_clean_csv = processed_dir / "failure_clean.csv"

        sensor_df.to_csv(sensor_clean_csv, index=False)
        failure_df.to_csv(failure_clean_csv, index=False)
        logger.info(f"Données nettoyées sauvegardées dans : {processed_dir}")

        # Rapport
        cleaning_report = {
            "date_nettoyage": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nb_sensor_initial": int(original_len_sensor),
            "nb_sensor_final": int(len(sensor_df)),
            "nb_failure_initial": int(original_len_failure),
            "nb_failure_final": int(len(failure_df)),
            "nb_doublons_sensor": int(duplicates_sensor),
            "nb_doublons_failure": int(duplicates_failure),
            "nb_ids_invalides": int(invalid_ids_count),
            "outliers_details": str(outliers_summary),
        }

        report_path = processed_dir / "cleaning_report.csv"
        pd.DataFrame([cleaning_report]).to_csv(report_path, index=False)
        logger.info(f"Rapport de nettoyage sauvegardé : {report_path}")

        return sensor_df, failure_df

    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des données: {str(e)}")
        raise

if __name__ == "__main__":
    clean_sensor_df, clean_failure_df = clean_data()

    print("\nRésumé des données capteurs nettoyées:")
    print(clean_sensor_df.describe(include="all"))

    print("\nRésumé des données de défaillance nettoyées:")
    print(clean_failure_df.describe(include="all"))