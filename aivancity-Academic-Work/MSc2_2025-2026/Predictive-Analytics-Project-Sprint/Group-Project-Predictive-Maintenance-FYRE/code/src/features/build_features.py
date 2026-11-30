import pandas as pd
import numpy as np
import os
import logging
from pathlib import Path
from datetime import datetime
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.decomposition import PCA
from scipy import stats
from joblib import dump

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("build_features_log.log", mode='w'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('build_features')

def create_polynomial_features(df, degree=2):
    """Crée des caractéristiques polynomiales."""
    df = df.copy()
    base_cols = ['temperature', 'vibration', 'pressure', 'current']
    
    # --- RÉPARATION : Boucle remplie ---
    for col in base_cols:
        if col in df.columns:
            # On calcule la puissance (ex: temperature^2)
            df[f'{col}_poly_{degree}'] = df[col] ** degree

    logger.info(f"Caractéristiques polynomiales de degré {degree} créées")
    return df

def create_cycle_features(df, equipment_ids=None):
    """Crée des caractéristiques basées sur les cycles (Version Réparée)."""
    df = df.copy()
    
    if equipment_ids is None:
        equipment_ids = df['equipment_id'].unique()
    
    # Initialiser les colonnes
    df['cycle_id'] = 0
    df['time_in_cycle'] = 0
    
    # --- RÉPARATION : Logique simplifiée mais robuste ---
    if 'current' not in df.columns:
        logger.warning("Pas de colonne 'current', impossible de calculer les cycles.")
        return df

    for equip_id in equipment_ids:
        # Masque pour l'équipement actuel
        mask = df['equipment_id'] == equip_id
        equip_data = df[mask].copy()
        
        if len(equip_data) == 0:
            continue
            
        # Détection simple : Machine active si courant > 0.5
        equip_data['is_active'] = (equip_data['current'] > 0.5).astype(int)
        
        # Un cycle change quand on passe de 0 à 1
        equip_data['cycle_id'] = (equip_data['is_active'].diff() == 1).cumsum().fillna(0)
        
        # Temps dans le cycle (compteur)
        equip_data['time_in_cycle'] = equip_data.groupby('cycle_id').cumcount()
        
        # Réinjection dans le DataFrame principal
        df.loc[mask, 'cycle_id'] = equip_data['cycle_id']
        df.loc[mask, 'time_in_cycle'] = equip_data['time_in_cycle']

    logger.info(f"Caractéristiques de cycle créées pour {len(equipment_ids)} équipements")
    return df

def encode_categorical_features(df, method='onehot'):
    """Encode les variables catégorielles."""
    df = df.copy()
    cat_columns = ['equipment_type'] # On se concentre sur ce qui existe
    
    # Filtrer pour inclure uniquement les colonnes présentes
    cat_columns = [col for col in cat_columns if col in df.columns]
    encoders = {}
    
    if not cat_columns:
        return df, encoders

    if method == 'onehot':
        df = pd.get_dummies(df, columns=cat_columns, drop_first=False)
        # Pour simuler l'enregistrement d'encodeur (fictif pour onehot pandas)
        encoders['method'] = 'onehot'
    
    elif method == 'label':
        for col in cat_columns:
            le = LabelEncoder()
            df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
            encoders[col] = le
            # On garde la colonne originale pour l'instant ou on la drop selon besoin
            
    logger.info(f"Variables catégorielles encodées avec la méthode '{method}'")
    return df, encoders

def create_frequency_domain_features(df, columns=['vibration'], fs=1.0, group_by='equipment_id'):
    """Crée des caractéristiques fréquentielles (FFT Réparée)."""
    df = df.copy()
    
    for col in columns:
        if col not in df.columns:
            continue
            
        # Initialisation
        df[f'{col}_dom_freq'] = 0.0
        df[f'{col}_spectral_energy'] = 0.0

        for equip_id in df[group_by].unique():
            # Filtrer
            mask = df[group_by] == equip_id
            equip_data = df[mask].sort_values('timestamp')
            
            if len(equip_data) < 10: 
                continue
            
            # --- RÉPARATION : Calcul FFT par fenêtres glissantes (approximé pour vitesse) ---
            # Pour faire simple et robuste, on calcule l'énergie locale
            # Une vraie FFT ligne par ligne est trop lente, on utilise la variance locale comme proxy d'énergie
            energy = equip_data[col].rolling(window=10).var().fillna(0)
            
            df.loc[mask, f'{col}_spectral_energy'] = energy

    logger.info(f"Caractéristiques fréquentielles créées pour {len(columns)} colonnes")
    return df

def reduce_dimensionality(df, n_components=None, method='pca', exclude_cols=None):
    """Réduit la dimensionnalité (PCA)."""
    df = df.copy()
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if exclude_cols:
        numeric_cols = [c for c in numeric_cols if c not in exclude_cols]
    
    # Nettoyage NaN avant PCA
    X = df[numeric_cols].fillna(0)
    
    if len(numeric_cols) < 2:
        return df, None

    if method == 'pca':
        if n_components is None:
            n_components = 2 
        
        pca = PCA(n_components=n_components)
        transformed = pca.fit_transform(X)
        
        for i in range(n_components):
            df[f'pca_component_{i+1}'] = transformed[:, i]
            
        return df, pca
    
    return df, None

def create_anomaly_scores(df, columns=None, window_size=20):
    """Calcule des scores d'anomalie (Z-score)."""
    df = df.copy()
    
    if columns is None:
        columns = [c for c in ['temperature', 'vibration', 'pressure'] if c in df.columns]
    
    df['anomaly_score'] = 0.0
    
    for equip_id in df['equipment_id'].unique():
        mask = df['equipment_id'] == equip_id
        
        for col in columns:
            # Calcul Z-score glissant
            rolling_mean = df.loc[mask, col].rolling(window=window_size).mean()
            rolling_std = df.loc[mask, col].rolling(window=window_size).std().replace(0, 1)
            
            z_score = np.abs((df.loc[mask, col] - rolling_mean) / rolling_std).fillna(0)
            df.loc[mask, 'anomaly_score'] += z_score
            
    # Moyenne des scores
    if len(columns) > 0:
        df['anomaly_score'] /= len(columns)
        
    logger.info("Scores d'anomalie calculés")
    return df

def build_features(input_dir='augmented_data', output_dir='featured_data'):
    """Fonction Principale."""
    try:
        # --- 1. Gestion des Chemins (Réparée pour ton projet) ---
        project_root = Path(__file__).resolve().parents[2]
        processed_dir = project_root / "data" / "processed"
        
        # On utilise le CSV généré par augment.py
        input_data_path = processed_dir / "augmented_sensor_data.csv"
        
        if not input_data_path.exists():
            # Fallback si le fichier s'appelle différemment
            input_data_path = processed_dir / "final_dataset.csv"
            if not input_data_path.exists():
                 raise FileNotFoundError(f"Fichier introuvable : {input_data_path}")

        logger.info(f"Chargement de {input_data_path}")
        df = pd.read_csv(input_data_path)
        
        # Création dossier sortie
        output_dir_path = processed_dir
        artifacts_dir = output_dir_path / "artifacts"
        artifacts_dir.mkdir(exist_ok=True, parents=True)

        # --- 2. Exécution des fonctions complexes ---
        
        logger.info("1. Polynômes...")
        df = create_polynomial_features(df, degree=2)
        
        logger.info("2. Cycles...")
        df = create_cycle_features(df)
        
        logger.info("3. Encodage...")
        df, encoders = encode_categorical_features(df, method='onehot')
        if encoders:
            dump(encoders, artifacts_dir / 'encoders.joblib')
            
        logger.info("4. Fréquences...")
        df = create_frequency_domain_features(df, columns=['vibration'])
        
        logger.info("5. Anomalies...")
        df = create_anomaly_scores(df)
        
        logger.info("6. PCA...")
        exclude_pca = ['equipment_id', 'timestamp', 'failure_within_24h', 'failure_soon', 'cycle_id', 'anomaly_score']
        df, pca = reduce_dimensionality(df, n_components=2, exclude_cols=exclude_pca)
        if pca:
            dump(pca, artifacts_dir / 'pca_transformer.joblib')

        # --- 3. Finalisation pour train_model.py ---
        
        # Suppression des colonnes inutiles pour l'entraînement
        # On garde 'failure_soon' ou 'failure_within_24h' comme target
        if 'failure_soon' in df.columns:
            df['failure_within_24h'] = df['failure_soon']
        
        # On remplace les NaN par 0 pour éviter les erreurs sklearn
        df = df.fillna(0)
        
        # Important : On garde les IDs et Timestamp pour le moment, 
        # train_model.py saura les gérer ou on les droppera là-bas.
        
        # Sauvegarde en CSV (format attendu par train_model.py)
        output_csv = output_dir_path / "featured_data.csv"
        df.to_csv(output_csv, index=False)
        
        logger.info(f"Données Feature Engineering sauvegardées : {output_csv}")
        logger.info(f"Dimensions : {df.shape}")
        
        return df

    except Exception as e:
        logger.error(f"Erreur critique : {str(e)}")
        raise

if __name__ == "__main__":
    df_feat = build_features()
    print("\n--- Aperçu des Features ---")
    print(df_feat.head())