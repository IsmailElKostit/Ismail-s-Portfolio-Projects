# Team : Ismail EL KOSTIT, Hamza FARISSI, El Mehdi RIADI
from multiprocessing.forkserver import set_forkserver_preload

## Préparation des données


import pandas as pd
import numpy as np

# Chargement du fichier csv
data = pd.read_csv("data/bank-full.csv"  # path made relative for publication; dataset not included, sep=";")

# Imputation des valeurs manquantes
for col in data.columns:
    if data[col].isnull().sum() > 0:
        if data[col].dtype in [np.float64, np.int64]:
            data[col].fillna(data[col].median(), inplace=True)
        else:
            data[col].fillna(data[col].mode()[0], inplace=True)

# 2. Détection et traitement des outliers (méthode de Tukey)
def remove_outliers_tukey(df, column):
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    return df[(df[column] >= lower) & (df[column] <= upper)]

# Appliquer la méthode à chaque colonne numérique, sans supprimer la colonne
numeric_cols = data.select_dtypes(include=[np.number]).columns
for col in numeric_cols:
    data = remove_outliers_tukey(data, col)

# 3. Encodage des variables qualitatives (One-Hot Encoding)
data_encoded = pd.get_dummies(data, drop_first=True)

## Analyses statistiques

#print(data.head())

#print(data.describe())