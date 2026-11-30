import pandas as pd
import matplotlib.pyplot as plt

# Load the CSV
df = pd.read_csv('pediatres_idf.csv', encoding='utf-8-sig')

# Keep top 15 cities only
ville_counts = df['Ville'].value_counts().head(15)

plt.figure(figsize=(14, 7))
bars = plt.bar(ville_counts.index, ville_counts.values, color='steelblue', edgecolor='black')

# Add value labels on top of each bar
for bar, val in zip(bars, ville_counts.values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
             str(val), ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.title('Top 15 villes avec le plus de pédiatres en Île-de-France', fontsize=14, fontweight='bold')
plt.xlabel('Ville', fontsize=12)
plt.ylabel('Nombre de pédiatres', fontsize=12)
plt.xticks(rotation=35, ha='right', fontsize=11)
plt.tight_layout()
plt.savefig('pediatres_top15.png', dpi=150)
plt.show()
print("✅ Histogramme sauvegardé : pediatres_top15.png")