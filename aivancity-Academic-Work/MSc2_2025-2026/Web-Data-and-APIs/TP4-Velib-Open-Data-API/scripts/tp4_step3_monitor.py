"""
TP4 - Étape 1.3 : Surveillance périodique d'une station + système d'alerte
---------------------------------------------------------------------------
Ce script :
  1. Lance une première requête pour trouver une station actuellement vide.
  2. Surveille cette station toutes les 2 minutes.
  3. Affiche une alerte dès qu'un vélo devient disponible.

Instructions :
    pip install requests
    python tp4_step3_monitor.py

Pour arrêter : Ctrl + C
"""

import requests
import time
from datetime import datetime

# ─────────────────────────────────────────────
# Paramètres API
# ─────────────────────────────────────────────
BASE_URL = (
    "https://data.opendatasoft.com/api/records/1.0/search/"
    "?dataset=velib-disponibilite-en-temps-reel%40parisdata"
    "&facet=overflowactivation&facet=creditcard"
    "&facet=kioskstate&facet=station_state"
)
POLL_INTERVAL_SECONDS = 120   # 2 minutes


def to_bool(value):
    """Convertit OUI/NON/1/0/True/False en entier 0 ou 1."""
    if isinstance(value, str):
        return 1 if value.strip().upper() in ("OUI", "YES", "TRUE", "1") else 0
    return int(bool(value))


def fetch_all_stations():
    """Retourne la liste de toutes les stations avec leurs champs."""
    params = {"start": 0, "rows": 2000}
    response = requests.get(BASE_URL, params=params, timeout=15)
    response.raise_for_status()
    records = response.json().get("records", [])
    stations = []
    for r in records:
        f = r.get("fields", {})
        stations.append({
            "station_id":        r.get("recordid", ""),
            "name":              f.get("name", "Inconnue"),
            "numbikesavailable": int(f.get("numbikesavailable", 0)),
            "ebike":             int(f.get("ebike", 0)),
            "mechanical":        int(f.get("mechanical", 0)),
            "capacity":          int(f.get("capacity", 0)),
            "is_renting":        to_bool(f.get("is_renting", 0)),
        })
    return stations


def find_empty_station(stations):
    """Renvoie la première station vide (0 vélo, mais bien installée et active)."""
    for s in stations:
        if s["numbikesavailable"] == 0 and s["is_renting"] == 1 and s["capacity"] > 0:
            return s
    return None


def get_station_status(target_id):
    """Interroge l'API et renvoie les données de la station ciblée."""
    stations = fetch_all_stations()
    for s in stations:
        if s["station_id"] == target_id:
            return s
    return None


# ─────────────────────────────────────────────
# 1. Trouver une station vide au démarrage
# ─────────────────────────────────────────────
print("=" * 60)
print("🚲  Vélib Monitor — TP4 Étape 1.3")
print("=" * 60)

print("\n📡 Recherche d'une station vide...")
all_stations = fetch_all_stations()
target = find_empty_station(all_stations)

if target is None:
    print("✅ Aucune station vide trouvée — toutes les stations ont des vélos !")
    print("   Modifiez find_empty_station() pour cibler une station spécifique.")
    raise SystemExit

print(f"\n🎯 Station surveillée sélectionnée :")
print(f"   Nom      : {target['name']}")
print(f"   ID       : {target['station_id']}")
print(f"   Capacité : {target['capacity']} bornettes")
print(f"   Vélos    : {target['numbikesavailable']} (état actuel)")

# ─────────────────────────────────────────────
# 2. Boucle de surveillance
# ─────────────────────────────────────────────
print(f"\n⏱  Surveillance toutes les {POLL_INTERVAL_SECONDS // 60} minutes. (Ctrl+C pour arrêter)\n")

iteration = 0
alert_sent = False

try:
    while True:
        iteration += 1
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = get_station_status(target["station_id"])

        if status is None:
            print(f"[{now}] ⚠️  Station introuvable dans la réponse API.")
        else:
            bikes = status["numbikesavailable"]
            ebike = status["ebike"]
            mech  = status["mechanical"]

            print(f"[{now}]  🔄 Itération #{iteration} — "
                  f"{bikes} vélo(s) disponible(s)  "
                  f"(⚡ {ebike} électrique(s) | 🔧 {mech} mécanique(s))")

            # ─── ALERTE ───────────────────────────────────────
            if bikes > 0 and not alert_sent:
                print("\n" + "🚨" * 30)
                print(f"  ALERTE ! Un vélo est maintenant disponible !")
                print(f"  Station  : {target['name']}")
                print(f"  Vélos    : {bikes}  (⚡ {ebike} / 🔧 {mech})")
                print(f"  Heure    : {now}")
                print("🚨" * 30 + "\n")
                alert_sent = True   # Une seule alerte par session

        time.sleep(POLL_INTERVAL_SECONDS)

except KeyboardInterrupt:
    print(f"\n\n🛑 Surveillance arrêtée après {iteration} itération(s).")