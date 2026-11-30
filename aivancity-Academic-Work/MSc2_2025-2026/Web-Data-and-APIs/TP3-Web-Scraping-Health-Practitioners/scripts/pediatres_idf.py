import time
import re
import pandas as pd
import matplotlib.pyplot as plt
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ── 1. Initialisation ─────────────────────────────────────────────────────────
chrome_options = Options()
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# ── 2. Ouvrir Doctolib ────────────────────────────────────────────────────────
driver.get("https://www.doctolib.fr/")
time.sleep(4)

# ── 3. Cookies ────────────────────────────────────────────────────────────────
try:
    bouton_cookie = WebDriverWait(driver, 6).until(
        EC.element_to_be_clickable((By.XPATH, '//*[@id="didomi-notice-agree-button"]/span'))
    )
    bouton_cookie.click()
    print("✅ Cookies acceptés")
    time.sleep(3)
except:
    print("Pas de bouton cookies détecté.")

# ── 4. Recherche pédiatre en Île-de-France ────────────────────────────────────
specialite_box = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.XPATH, '//input[@placeholder="Nom, spécialité, établissement,..."]'))
)
specialite_box.click()
specialite_box.send_keys("Pédiatre")
time.sleep(2)
try:
    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, '//ul[@role="listbox"]//li[1]'))
    ).click()
except:
    specialite_box.send_keys(Keys.RETURN)
time.sleep(1)

ville_box = driver.find_element(By.XPATH, '//input[@placeholder="Où ?"]')
ville_box.click()
ville_box.send_keys("Île-de-France")
time.sleep(2)
try:
    WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, '//ul[@role="listbox"]//li[1]'))
    ).click()
except:
    ville_box.send_keys(Keys.RETURN)
time.sleep(1)

try:
    driver.find_element(By.XPATH, '//button[contains(text(),"Rechercher")]').click()
except:
    ville_box.send_keys(Keys.RETURN)

print("✅ Recherche lancée : Pédiatre en Île-de-France")
time.sleep(6)

# ── 5. Scraper toutes les pages ───────────────────────────────────────────────
all_text = []
page_num = 1

while True:
    print(f"\n📄 Page {page_num} en cours...")

    for _ in range(5):
        driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(0.4)
    time.sleep(2)

    page_text = driver.find_element(By.TAG_NAME, 'body').text
    all_text.append(page_text)
    print(f"   {len(page_text)} caractères extraits")

    if len(page_text) < 500:
        print("   Page vide ou bloquée, fin du scraping.")
        break

    # Navigate to next page
    next_page_num = page_num + 1
    links = driver.find_elements(By.XPATH, f'//a[contains(@href,"page={next_page_num}")]')
    if links:
        next_href = links[0].get_attribute('href')
        print(f"   ➡️  Aller à page {next_page_num}")
        driver.get(next_href)
        time.sleep(6)
        page_num += 1
    else:
        print("   Pas de page suivante, fin du scraping.")
        break

driver.quit()
print("\n✅ Scraping terminé.")

# ── 6. Traitement du texte ────────────────────────────────────────────────────
noms     = []
prenoms  = []
adresses = []
villes   = []

for text in all_text:
    lines = text.split('\n')
    for i, line in enumerate(lines):
        line = line.strip()
        if re.match(r'^(Dr|Pr)\.?\s+\w+', line):
            full_name = re.sub(r'^(Dr|Pr)\.?\s+', '', line)
            parts = full_name.split(' ', 1)
            prenom = parts[0] if len(parts) > 0 else ''
            nom    = parts[1] if len(parts) > 1 else ''

            adresse = ''
            ville   = ''
            for j in range(i+1, min(i+8, len(lines))):
                if re.search(r'\d{5}', lines[j]):
                    rue   = lines[j-1].strip() if j > 0 else ''
                    code_ville = lines[j].strip()
                    if rue and not re.match(r'^(Dr|Pr)\.?\s+', rue) and not re.match(r'^\d+$', rue):
                        adresse = rue + ', ' + code_ville
                    else:
                        adresse = code_ville
                    # Extract city name after postal code e.g. "75015 Paris" → "Paris"
                    ville_match = re.search(r'\d{5}\s+(.+)', code_ville)
                    ville = ville_match.group(1).strip() if ville_match else code_ville
                    break

            noms.append(nom)
            prenoms.append(prenom)
            adresses.append(adresse)
            villes.append(ville)

# ── 7. Sauvegarde CSV ─────────────────────────────────────────────────────────
df = pd.DataFrame({
    'Nom'    : noms,
    'Prénom' : prenoms,
    'Adresse': adresses,
    'Ville'  : villes
})
df = df.drop_duplicates()

print(f"\n📊 {len(df)} pédiatres trouvés")
print(df.head(15))

df.to_csv('pediatres_idf.csv', index=False, encoding='utf-8-sig')
print("\n✅ Fichier sauvegardé : pediatres_idf.csv")

# ── 8. Histogramme par ville ──────────────────────────────────────────────────
ville_counts = df['Ville'].value_counts()

plt.figure(figsize=(14, 6))
ville_counts.plot(kind='bar', color='steelblue', edgecolor='black')
plt.title('Nombre de pédiatres par ville en Île-de-France', fontsize=14)
plt.xlabel('Ville', fontsize=12)
plt.ylabel('Nombre de pédiatres', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('pediatres_idf_histogram.png', dpi=150)
plt.show()
print("✅ Histogramme sauvegardé : pediatres_idf_histogram.png")