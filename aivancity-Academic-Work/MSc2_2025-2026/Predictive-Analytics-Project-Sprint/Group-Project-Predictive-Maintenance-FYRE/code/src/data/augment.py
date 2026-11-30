import pandas as pd
import numpy as np
import logging
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import timedelta

# --- Configuration Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("augment_log.log", mode='w'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('augment')

def create_time_features(df):
    """Crée des caractéristiques temporelles (Heure, Jour, etc.)"""
    df = df.copy()
    
    # Extraction des infos de date
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['day_of_month'] = df['timestamp'].dt.day
    df['month'] = df['timestamp'].dt.month
    
    # Indicateurs jour/nuit (ex: nuit entre 22h et 6h)
    df['is_night'] = df['hour'].apply(lambda x: 1 if (x >= 22 or x < 6) else 0)
    
    # Indicateur weekend (Samedi=5, Dimanche=6)
    df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
    
    return df

def create_rolling_features(df, window_sizes=[3, 24]):
    """Crée des moyennes glissantes (lissage des données)."""
    # Tri indispensable pour que le calcul temporel soit juste
    df = df.sort_values(by=['equipment_id', 'timestamp'])
    
    # Colonnes numériques issues des capteurs
    numeric_cols = ['temperature', 'vibration', 'pressure', 'current']
    
    for window in window_sizes:
        # On groupe par machine pour ne pas mélanger les données d'équipements différents
        grouped = df.groupby('equipment_id')[numeric_cols]
        
        # Calcul moyenne et écart-type sur la fenêtre (ex: 3h, 24h)
        # min_periods=1 évite les NaN au début de la série
        roll_mean = grouped.rolling(window=window, min_periods=1).mean().reset_index(0, drop=True)
        roll_std = grouped.rolling(window=window, min_periods=1).std().reset_index(0, drop=True)
        
        # Renommage et fusion
        df[f'temp_mean_{window}h'] = roll_mean['temperature']
        df[f'vib_mean_{window}h'] = roll_mean['vibration']
        df[f'press_mean_{window}h'] = roll_mean['pressure']
        df[f'curr_mean_{window}h'] = roll_mean['current']
        
        df[f'temp_std_{window}h'] = roll_std['temperature']
        df[f'vib_std_{window}h'] = roll_std['vibration']
        # On remplace les NaN de l'écart-type (qui arrivent sur la 1ère ligne) par 0
        df = df.fillna(0)
    
    return df

def create_lag_features(df, lags=[1, 6]):
    """Crée des décalages (valeur il y a 1h, il y a 6h...)."""
    df = df.sort_values(by=['equipment_id', 'timestamp'])
    numeric_cols = ['temperature', 'vibration', 'pressure', 'current']
    
    for lag in lags:
        for col in numeric_cols:
            # Shift : décalage temporel vers le bas
            df[f'{col}_lag_{lag}'] = df.groupby('equipment_id')[col].shift(lag)
            # Différence : permet de voir la vitesse de changement
            df[f'{col}_diff_{lag}'] = df[col] - df[f'{col}_lag_{lag}']
            
    # FIX: Remplacement de 'method=bfill' par 'bfill()' pour éviter le FutureWarning
    df = df.bfill()
    return df

def add_target_variable(sensor_df, failure_df, window_hours=24):
    """
    Crée la CIBLE (Y) : 'failure_soon'
    1 = Panne dans les prochaines 24h.
    0 = Pas de panne prévue.
    """
    sensor_df = sensor_df.copy()
    sensor_df['failure_soon'] = 0
    
    # Conversion sécurité des timestamps de panne
    failure_df['failure_timestamp'] = pd.to_datetime(failure_df['failure_timestamp'])
    
    for _, failure in failure_df.iterrows():
        machine = failure['equipment_id']
        fail_time = failure['failure_timestamp']
        # Fenêtre de prédiction définie dans le scénario
        start_danger = fail_time - timedelta(hours=window_hours)
        
        # On marque à 1 les lignes de capteurs précédant la panne
        mask = (
            (sensor_df['equipment_id'] == machine) &
            (sensor_df['timestamp'] >= start_danger) &
            (sensor_df['timestamp'] <= fail_time)
        )
        sensor_df.loc[mask, 'failure_soon'] = 1
        
    return sensor_df

def augment_data():
    """Fonction principale d'augmentation des données."""
    try:
        # --- 1. Gestion des Chemins ---
        # Remonte de 2 niveaux depuis src/data/ pour trouver la racine
        project_root = Path(__file__).resolve().parents[2]
        processed_dir = project_root / "data" / "processed"
        
        logger.info(f"Racine projet : {project_root}")
        
        sensor_path = processed_dir / "sensor_clean.csv"
        failure_path = processed_dir / "failure_clean.csv"
        
        if not sensor_path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {sensor_path}. Lancez clean.py d'abord !")

        # --- 2. Chargement ---
        sensor_df = pd.read_csv(sensor_path)
        failure_df = pd.read_csv(failure_path)
        sensor_df['timestamp'] = pd.to_datetime(sensor_df['timestamp'])
        
        # --- 3. Création des Features ---
        logger.info("Ajout des features temporelles...")
        sensor_df = create_time_features(sensor_df)
        
        logger.info("Calcul des moyennes glissantes...")
        sensor_df = create_rolling_features(sensor_df, window_sizes=[3, 24])
        
        logger.info("Calcul des lags...")
        sensor_df = create_lag_features(sensor_df, lags=[1])
        
        logger.info("Création de la variable cible 'failure_soon'...")
        sensor_df = add_target_variable(sensor_df, failure_df, window_hours=24)
        
        # --- 4. Sauvegarde ---
        output_path = processed_dir / "augmented_sensor_data.csv"
        sensor_df.to_csv(output_path, index=False)
        
        logger.info(f"Terminé ! Dimensions finales : {sensor_df.shape}")
        
        # Vérification de l'équilibre des classes
        target_counts = sensor_df['failure_soon'].value_counts()
        logger.info(f"Distribution de la cible :\n{target_counts}")

        return sensor_df

    except Exception as e:
        logger.error(f"Erreur lors de l'augmentation : {e}")
        raise

if __name__ == "__main__":
    df_augmented = augment_data()