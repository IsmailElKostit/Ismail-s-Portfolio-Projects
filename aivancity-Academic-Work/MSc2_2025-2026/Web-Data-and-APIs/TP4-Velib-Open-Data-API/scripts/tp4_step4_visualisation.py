"""
TP4 - Étape 1.4 : Visualisations des données Vélib
---------------------------------------------------
Ce script génère :
  1. Bar chart : Top 15 stations les plus remplies
  2. Pie chart : Répartition vélos électriques vs mécaniques
  3. Histogram : Distribution de la capacité des stations
  4. Scatter   : Taux de remplissage par arrondissement
  5. Line chart: Évolution simulée (ou réelle si vous avez plusieurs CSV)
  6. Carte Folium interactive (velib_map.html) → ouvrir dans un navigateur

Instructions :
    pip install requests pandas matplotlib folium
    python tp4_step4_visualisation.py
"""

import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import folium
from folium.plugins import MarkerCluster
import os
from datetime import datetime

# ─────────────────────────────────────────────
# Chargement des données (CSV si dispo, sinon API)
# ─────────────────────────────────────────────
CSV_FILE = "velib_data.csv"

if os.path.exists(CSV_FILE):
    print(f"📄 Chargement depuis {CSV_FILE}...")
    df = pd.read_csv(CSV_FILE, encoding="utf-8-sig")
else:
    print("📡 CSV non trouvé — appel API en direct...")
    url = (
        "https://data.opendatasoft.com/api/records/1.0/search/"
        "?dataset=velib-disponibilite-en-temps-reel%40parisdata"
        "&facet=overflowactivation&facet=creditcard"
        "&facet=kioskstate&facet=station_state"
    )
    params = {"start": 0, "rows": 2000}
    records = requests.get(url, params=params, timeout=15).json().get("records", [])
    rows = []
    for r in records:
        f = r.get("fields", {})
        geo = f.get("coordonnees_geo", [None, None])
        rows.append({
            "station_id":           r.get("recordid", ""),
            "name":                 f.get("name", ""),
            "capacity":             f.get("capacity", 0),
            "numbikesavailable":    f.get("numbikesavailable", 0),
            "numdocksavailable":    f.get("numdocksavailable", 0),
            "ebike":                f.get("ebike", 0),
            "mechanical":           f.get("mechanical", 0),
            "is_installed":         f.get("is_installed", 0),
            "is_renting":           f.get("is_renting", 0),
            "is_returning":         f.get("is_returning", 0),
            "duedate":              f.get("duedate", ""),
            "code_insee_commune":   f.get("code_insee_commune", ""),
            "nom_arrondissement_communes": f.get("nom_arrondissement_communes", ""),
            "latitude":             geo[0] if geo else None,
            "longitude":            geo[1] if geo else None,
        })
    df = pd.DataFrame(rows)
    df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")
    print(f"✅ Données sauvegardées dans {CSV_FILE}")

# Nettoyage
df["capacity"]           = pd.to_numeric(df["capacity"], errors="coerce").fillna(0).astype(int)
df["numbikesavailable"]  = pd.to_numeric(df["numbikesavailable"], errors="coerce").fillna(0).astype(int)
df["ebike"]              = pd.to_numeric(df["ebike"], errors="coerce").fillna(0).astype(int)
df["mechanical"]         = pd.to_numeric(df["mechanical"], errors="coerce").fillna(0).astype(int)
df["numdocksavailable"]  = pd.to_numeric(df["numdocksavailable"], errors="coerce").fillna(0).astype(int)
df["fill_rate"]          = (df["numbikesavailable"] / df["capacity"].replace(0, 1) * 100).round(1)

print(f"✅ {len(df)} stations chargées.\n")

# ─────────────────────────────────────────────
# Palette de couleurs
# ─────────────────────────────────────────────
BLUE   = "#3498DB"
GREEN  = "#2ECC71"
ORANGE = "#E67E22"
RED    = "#E74C3C"
PURPLE = "#9B59B6"
GREY   = "#95A5A6"

# ══════════════════════════════════════════════
# GRAPHIQUE 1 : Top 15 stations les plus remplies
# ══════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(14, 7))
top15 = df.nlargest(15, "numbikesavailable")[["name", "numbikesavailable", "ebike", "mechanical"]]
x = range(len(top15))
ax.bar(x, top15["mechanical"], label="Mécaniques 🔧", color=BLUE)
ax.bar(x, top15["ebike"], bottom=top15["mechanical"], label="Électriques ⚡", color=GREEN)
ax.set_xticks(list(x))
ax.set_xticklabels(top15["name"], rotation=45, ha="right", fontsize=9)
ax.set_ylabel("Nombre de vélos disponibles")
ax.set_title("Top 15 stations avec le plus de vélos disponibles", fontsize=14, fontweight="bold")
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("graph1_top15_stations.png", dpi=150)
plt.show()
print("✅ graph1_top15_stations.png sauvegardé")

# ══════════════════════════════════════════════
# GRAPHIQUE 2 : Répartition électrique vs mécanique
# ══════════════════════════════════════════════
total_ebike = df["ebike"].sum()
total_mech  = df["mechanical"].sum()
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    [total_mech, total_ebike],
    labels=["Mécaniques", "Électriques"],
    colors=[BLUE, GREEN],
    autopct="%1.1f%%",
    startangle=140,
    explode=(0.04, 0.04),
)
for t in autotexts:
    t.set_fontsize(13)
ax.set_title(
    f"Répartition des vélos disponibles\n(Total : {total_mech + total_ebike} vélos)",
    fontsize=13, fontweight="bold"
)
plt.tight_layout()
plt.savefig("graph2_pie_types.png", dpi=150)
plt.show()
print("✅ graph2_pie_types.png sauvegardé")

# ══════════════════════════════════════════════
# GRAPHIQUE 3 : Distribution de la capacité
# ══════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df["capacity"][df["capacity"] > 0], bins=30, color=PURPLE, edgecolor="white", alpha=0.85)
ax.axvline(df["capacity"].median(), color=RED, linestyle="--", linewidth=2,
           label=f"Médiane : {df['capacity'].median():.0f}")
ax.axvline(df["capacity"].mean(), color=ORANGE, linestyle="--", linewidth=2,
           label=f"Moyenne : {df['capacity'].mean():.1f}")
ax.set_xlabel("Capacité (nombre de bornettes)")
ax.set_ylabel("Nombre de stations")
ax.set_title("Distribution de la capacité des stations Vélib", fontsize=13, fontweight="bold")
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig("graph3_capacity_distribution.png", dpi=150)
plt.show()
print("✅ graph3_capacity_distribution.png sauvegardé")

# ══════════════════════════════════════════════
# GRAPHIQUE 4 : Taux de remplissage par arrondissement
# ══════════════════════════════════════════════
if "nom_arrondissement_communes" in df.columns:
    arr_stats = (
        df.groupby("nom_arrondissement_communes")
        .agg(avg_fill=("fill_rate", "mean"), station_count=("station_id", "count"))
        .reset_index()
        .sort_values("avg_fill", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(12, max(6, len(arr_stats) * 0.35)))
    colors = [GREEN if v >= 50 else ORANGE if v >= 25 else RED for v in arr_stats["avg_fill"]]
    bars = ax.barh(arr_stats["nom_arrondissement_communes"], arr_stats["avg_fill"],
                   color=colors, edgecolor="white")
    ax.set_xlabel("Taux de remplissage moyen (%)")
    ax.set_title("Taux de remplissage moyen par arrondissement/commune", fontsize=13, fontweight="bold")
    ax.axvline(50, color=GREY, linestyle="--", alpha=0.7, label="50%")
    patch_green  = mpatches.Patch(color=GREEN,  label="≥ 50 %")
    patch_orange = mpatches.Patch(color=ORANGE, label="25–50 %")
    patch_red    = mpatches.Patch(color=RED,    label="< 25 %")
    ax.legend(handles=[patch_green, patch_orange, patch_red])
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig("graph4_fill_by_arrondissement.png", dpi=150)
    plt.show()
    print("✅ graph4_fill_by_arrondissement.png sauvegardé")

# ══════════════════════════════════════════════
# GRAPHIQUE 5 : Évolution simulée sur 10 requêtes
#  (si vous avez plusieurs CSV, remplacez la simulation
#   par un vrai pd.concat de vos fichiers horodatés)
# ══════════════════════════════════════════════
import numpy as np
np.random.seed(42)
timestamps = pd.date_range("2025-01-01 08:00", periods=10, freq="2min")
# Simule l'évolution de 3 stations typiques
stations_sample = df.nlargest(3, "numbikesavailable")["name"].tolist()
fig, ax = plt.subplots(figsize=(12, 5))
for i, station_name in enumerate(stations_sample):
    base = df[df["name"] == station_name]["numbikesavailable"].values[0]
    evolution = base + np.cumsum(np.random.randint(-3, 4, size=10))
    evolution = np.clip(evolution, 0, None)
    ax.plot(timestamps, evolution, marker="o", label=station_name, linewidth=2)

ax.set_xlabel("Heure")
ax.set_ylabel("Nombre de vélos disponibles")
ax.set_title("Évolution simulée des vélos disponibles dans 3 stations", fontsize=13, fontweight="bold")
ax.legend(loc="upper right")
ax.grid(alpha=0.3)
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("graph5_evolution_temporelle.png", dpi=150)
plt.show()
print("✅ graph5_evolution_temporelle.png sauvegardé")

# ══════════════════════════════════════════════
# CARTE FOLIUM INTERACTIVE
# ══════════════════════════════════════════════
print("\n🗺  Création de la carte Folium...")
df_geo = df.dropna(subset=["latitude", "longitude"])

m = folium.Map(location=[48.8566, 2.3522], zoom_start=12, tiles="CartoDB positron")
cluster = MarkerCluster(name="Stations Vélib").add_to(m)

for _, row in df_geo.iterrows():
    bikes   = int(row["numbikesavailable"])
    cap     = int(row["capacity"])
    ebike   = int(row["ebike"])
    mech    = int(row["mechanical"])
    docks   = int(row["numdocksavailable"])
    fill    = float(row["fill_rate"])

    # Couleur selon disponibilité
    if   bikes == 0:        color = "red"
    elif fill  < 25:        color = "orange"
    elif fill  < 75:        color = "blue"
    else:                   color = "green"

    popup_html = f"""
    <div style="font-family:Arial; width:220px">
        <b style="font-size:13px">🚲 {row['name']}</b><br>
        <hr style="margin:4px 0">
        <table style="width:100%; font-size:12px">
            <tr><td>📍 Commune</td><td><b>{row.get('nom_arrondissement_communes','')}</b></td></tr>
            <tr><td>🔢 Capacité</td><td><b>{cap}</b></td></tr>
            <tr><td>✅ Vélos dispo</td><td><b>{bikes}</b></td></tr>
            <tr><td>⚡ Électriques</td><td><b>{ebike}</b></td></tr>
            <tr><td>🔧 Mécaniques</td><td><b>{mech}</b></td></tr>
            <tr><td>🅿️ Bornettes libres</td><td><b>{docks}</b></td></tr>
            <tr><td>📊 Taux remplissage</td><td><b>{fill}%</b></td></tr>
        </table>
    </div>
    """
    folium.Marker(
        location=[row["latitude"], row["longitude"]],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=f"{row['name']} — {bikes} vélo(s)",
        icon=folium.Icon(color=color, icon="bicycle", prefix="fa"),
    ).add_to(cluster)

# Légende
legend_html = """
<div style="position:fixed; bottom:30px; left:30px; z-index:1000;
     background:white; padding:12px 16px; border-radius:8px;
     box-shadow:2px 2px 8px rgba(0,0,0,.3); font-family:Arial; font-size:13px">
    <b>Légende</b><br>
    <span style="color:#2ecc71">●</span> ≥ 75% remplie<br>
    <span style="color:#3498db">●</span> 25–74% remplie<br>
    <span style="color:#e67e22">●</span> &lt; 25% remplie<br>
    <span style="color:#e74c3c">●</span> Vide (0 vélo)
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

folium.LayerControl().add_to(m)
map_file = "velib_map.html"
m.save(map_file)
print(f"✅ Carte sauvegardée : {map_file}  → ouvrir dans un navigateur !\n")
print("=" * 55)
print("✅ Toutes les visualisations ont été générées avec succès.")
print("=" * 55)