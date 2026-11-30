"""
Module d'extraction des données pour la maintenance prédictive.
Ce module charge les données brutes depuis les fichiers CSV.
"""
import pandas as pd
import os
import logging
from pathlib import Path
from datetime import datetime

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger('extract')

def extract_data(sensor_file_path=None, failure_file_path=None, output_dir=None):
    """
    Extrait les données des fichiers CSV et les sauvegarde dans un format structuré.
    
    Args:
        sensor_file_path (str): Chemin vers le fichier de données capteurs
        failure_file_path (str): Chemin vers le fichier de journal des défaillances
        output_dir (str): Répertoire de sortie pour les données extraites
    
    Returns:
        tuple: (DataFrame des capteurs, DataFrame des défaillances)
    """
    try:
        # --- Gestion intelligente des chemins ---
        current_file = Path(__file__).resolve()
        project_root = current_file.parents[2]

        # Si output_dir n'est pas fourni, on le crée par défaut
        if output_dir is None:
            output_dir = project_root / "data" / "processed" / "extracted_data"
        else:
            output_dir = Path(output_dir)
        
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Répertoire de sortie vérifié: {output_dir}")

        # Si les chemins d'entrée ne sont pas fournis, on devine
        if sensor_file_path is None:
            sensor_file_path = project_root / "data" / "raw" / "predictive_maintenance_sensor_data.csv"
        if failure_file_path is None:
            failure_file_path = project_root / "data" / "raw" / "predictive_maintenance_failure_logs.csv"

        # Vérification de l'existence des fichiers
        if not os.path.exists(sensor_file_path):
            raise FileNotFoundError(f"Fichier capteurs introuvable: {sensor_file_path}")
        if not os.path.exists(failure_file_path):
            raise FileNotFoundError(f"Fichier pannes introuvable: {failure_file_path}")

        # --- Extraction ---
        logger.info(f"Extraction des données de capteurs depuis {sensor_file_path}")
        sensor_data = pd.read_csv(sensor_file_path)
        
        # Conversion des dates
        if 'timestamp' in sensor_data.columns:
            sensor_data['timestamp'] = pd.to_datetime(sensor_data['timestamp'])
        
        logger.info(f"Extraction des données de défaillance depuis {failure_file_path}")
        failure_data = pd.read_csv(failure_file_path)
        
        if 'failure_timestamp' in failure_data.columns:
            failure_data['failure_timestamp'] = pd.to_datetime(failure_data['failure_timestamp'])
        
        # --- Sauvegarde ---
        # On sauvegarde en CSV pour compatibilité
        sensor_out = output_dir / "sensor_data.csv"
        failure_out = output_dir / "failure_data.csv"
        
        sensor_data.to_csv(sensor_out, index=False)
        failure_data.to_csv(failure_out, index=False)
        
        # On tente aussi le Parquet pour __init__.py (si pyarrow est là)
        try:
            sensor_data.to_parquet(output_dir / "sensor_data.parquet", index=False)
        except ImportError:
            pass 

        logger.info(f"Données extraites et sauvegardées dans {output_dir}")
        logger.info(f"Forme des données de capteurs: {sensor_data.shape}")
        
        return sensor_data, failure_data
    
    except Exception as e:
        logger.error(f"Erreur lors de l'extraction des données: {str(e)}")
        raise e

if __name__ == "__main__":
    extract_data()