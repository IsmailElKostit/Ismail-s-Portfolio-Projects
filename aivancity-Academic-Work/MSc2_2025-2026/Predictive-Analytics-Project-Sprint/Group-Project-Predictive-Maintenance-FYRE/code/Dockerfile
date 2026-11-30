# 1) Image de base
FROM python:3.10-slim
 
# 2) Empêcher Python de bufferiser (logs visibles)
ENV PYTHONUNBUFFERED=1
 
# 3) Créer un dossier de travail dans le conteneur
WORKDIR /app
 
# 4) Copier uniquement les requirements d'abord (optimisation du cache)
COPY requirements.txt .
 
# 5) Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt
 
# 6) Copier le reste du projet dans l'image
COPY . .
 
# 7) Commande par défaut
# On teste juste que le script d'entraînement se lance bien
CMD ["python", "src/models/train_model.py", "--help"]