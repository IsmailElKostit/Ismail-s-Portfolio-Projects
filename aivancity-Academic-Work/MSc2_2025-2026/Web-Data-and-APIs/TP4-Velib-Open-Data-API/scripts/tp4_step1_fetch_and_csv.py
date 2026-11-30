"""
TP4 - Étape 1.1 & 1.2 : Extraction et stockage des données Vélib dans un CSV
---------------------------------------------------------------------------
Instructions :
    pip install requests pandas
    python tp4_step1_fetch_and_csv.py
Le fichier 'velib_data.csv' sera créé dans le même dossier.
"""

import requests
import pandas as pd
import json
from datetime import datetime

# ─────────────────────────────────────────────
# 1.1 - Appel API Vélib
# ─────────────────────────────────────────────
url = (
    "https://data.opendatasoft.com/api/records/1.0/search/"
    "?dataset=velib-disponibilite-en-temps-reel%40parisdata"
    "&facet=overflowactivation&facet=creditcard"
    "&facet=kioskstate&facet=station_state"
)

start = 0
rows = 2000
params = {"start": start, "rows": rows}

print("📡 Connexion à l'API Vélib...")
response = requests.get(url, params=params)
response.raise_for_status()
answer = response.json()

records = answer.get("records", [])
print(f"✅ {len(records)} stations récupérées.")

# ─────────────────────────────────────────────
# 1.2 - Extraction des champs pertinents
# ─────────────────────────────────────────────
rows_data = []

for record in records:
    fields = record.get("fields", {})

    # Coordonnées géographiques
    geo = fields.get("coordonnees_geo", [None, None])
    lat = geo[0] if geo and len(geo) >= 2 else None
    lon = geo[1] if geo and len(geo) >= 2 else None

    rows_data.append({
        "station_id":               record.get("recordid", ""),
        "name":                     fields.get("name", ""),
        "capacity":                 fields.get("capacity", 0),
        "numbikesavailable":        fields.get("numbikesavailable", 0),
        "numdocksavailable":        fields.get("numdocksavailable", 0),
        "ebike":                    fields.get("ebike", 0),
        "mechanical":               fields.get("mechanical", 0),
        "is_installed":             fields.get("is_installed", 0),
        "is_renting":               fields.get("is_renting", 0),
        "is_returning":             fields.get("is_returning", 0),
        "duedate":                  fields.get("duedate", ""),
        "code_insee_commune":       fields.get("code_insee_commune", ""),
        "nom_arrondissement_communes": fields.get("nom_arrondissement_communes", ""),
        "latitude":                 lat,
        "longitude":                lon,
        "collected_at":             datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })

# ─────────────────────────────────────────────
# Sauvegarde CSV
# ─────────────────────────────────────────────
df = pd.DataFrame(rows_data)
output_file = "velib_data.csv"
df.to_csv(output_file, index=False, encoding="utf-8-sig")

print(f"\n📄 Fichier CSV créé : {output_file}")
print(f"   Colonnes  : {list(df.columns)}")
print(f"   Lignes    : {len(df)}")
print("\n🔎 Aperçu des 5 premières lignes :")
print(df[["name", "numbikesavailable", "ebike", "mechanical", "capacity"]].head())

# Stats rapides
empty_stations = df[df["numbikesavailable"] == 0]
print(f"\n⚠️  Stations vides (0 vélo disponible) : {len(empty_stations)}")
if not empty_stations.empty:
    print("   Exemples :")
    print(empty_stations[["station_id", "name"]].head(5).to_string(index=False))