# monitors.py
"""
Ce module définit les moniteurs chargés de traiter les anomalies.
"""
from abc import ABC, abstractmethod, ABCMeta
from typing import List

# Importations depuis notre projet
from anomalies import Anomalie, Incendie, FuiteDeGaz, SouciRefroidissement

# Métaclasse combinée pour Singleton + ABC
class SingletonABCMeta(ABCMeta):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwargs)
            cls._instances[cls] = instance
        return cls._instances[cls]

# --- CLASSE DE BASE DÉFINIE EN PREMIER ---
class Moniteur(ABC, metaclass=SingletonABCMeta):
    """Moniteur abstrait qui définit l'interface pour traiter les anomalies."""
    @abstractmethod
    def traiter(self, anomalie: Anomalie):
        pass

# --- CLASSES ENFANTS DÉFINIES ENSUITE ---
class MoniteurA(Moniteur):
    """Moniteur A: traite les incendies et problèmes de refroidissement."""
    def traiter(self, anomalie: Anomalie) -> str:
        if isinstance(anomalie, (Incendie, SouciRefroidissement)):
            message = f"Moniteur A: Anomalie traitée -> {anomalie}"
            return message
        return None

class MoniteurB(Moniteur):
    """Moniteur B: traite les fuites de gaz et les garde en mémoire."""
    _incidents_memoire: List[FuiteDeGaz] = []

    def traiter(self, anomalie: Anomalie) -> str:
        if isinstance(anomalie, FuiteDeGaz):
            message = f"Moniteur B: Enregistrement -> {anomalie}"
            self._incidents_memoire.append(anomalie)
            return message
        return None

    def afficher_historique(self):
        print("\n--- Historique des incidents du Moniteur B ---")
        if not self._incidents_memoire:
            print("Aucun incident de gaz enregistré.")
        else:
            for incident in self._incidents_memoire:
                print(f"- {incident}")
        print("---------------------------------------------")