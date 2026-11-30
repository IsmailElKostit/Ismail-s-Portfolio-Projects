# anomalies.py
"""
Ce module définit la structure des anomalies.
Il contient la classe de base abstraite 'Anomalie' et toutes les
implémentations concrètes (Incendie, FuiteDeGaz, etc.).
"""
from abc import ABC, abstractmethod

class Anomalie(ABC):
    """
    Classe abstraite représentant une anomalie générique dans le bâtiment.
    """
    def __init__(self, source: int, description: str):
        self.source = source
        self.description = description

    @abstractmethod
    def __str__(self):
        """Méthode pour afficher les informations de l'anomalie."""
        pass

class Incendie(Anomalie):
    """Anomalie concrète pour un incendie."""
    def __init__(self, source: int):
        super().__init__(source, "Détection d'un incendie")

    def __str__(self):
        return f"[Alerte Incendie] {self.description} dans la salle {self.source}."

class FuiteDeGaz(Anomalie):
    """Anomalie concrète pour une fuite de gaz."""
    def __init__(self, source: int):
        super().__init__(source, "Détection d'une fuite de gaz")

    def __str__(self):
        return f"[Alerte Gaz] {self.description} dans la salle {self.source}."

class SouciRefroidissement(Anomalie):
    """Anomalie concrète pour un problème de refroidissement."""
    def __init__(self, source: int):
        super().__init__(source, "Détection d'un problème de refroidissement")

    def __str__(self):
        return f"[Alerte Technique] {self.description} dans la salle {self.source}."