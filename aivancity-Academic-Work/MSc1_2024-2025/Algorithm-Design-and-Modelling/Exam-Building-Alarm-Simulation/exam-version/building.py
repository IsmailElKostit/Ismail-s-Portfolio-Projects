# building.py
"""
Ce module définit la structure du bâtiment et de ses composants.
"""
import random
from typing import List, Type, Tuple  # <-- IMPORT CORRIGÉ

# Importations depuis les autres modules du projet
from anomalies import Anomalie, Incendie, FuiteDeGaz, SouciRefroidissement
from monitors import Moniteur


class Salle:
    """Représente une salle du bâtiment."""

    def __init__(self, numero: int, anomalies_possibles: List[Type[Anomalie]], moniteurs: List[Moniteur]):
        self.numero = numero
        self.anomalies_possibles = anomalies_possibles
        self.moniteurs = moniteurs

    def creer_anomalie_aleatoire(self) -> Tuple[Anomalie, List[str]]:
        """Crée, notifie et retourne une anomalie et les logs des moniteurs."""
        if not self.anomalies_possibles:
            return None, ["Aucune anomalie possible."]

        type_anomalie_choisi = random.choice(self.anomalies_possibles)
        nouvelle_anomalie = type_anomalie_choisi(source=self.numero)

        logs = self._notifier_moniteurs(nouvelle_anomalie)

        return nouvelle_anomalie, logs

    def _notifier_moniteurs(self, anomalie: Anomalie) -> List[str]:
        """Notifie les moniteurs et collecte leurs réponses."""
        logs = []
        for moniteur in self.moniteurs:
            reponse = moniteur.traiter(anomalie)
            if reponse:
                logs.append(reponse)
        return logs


class Batiment:
    """Représente le bâtiment avec ses salles."""

    def __init__(self, monitorA: Moniteur, monitorB: Moniteur):
        # Association des salles aux moniteurs et aux anomalies possibles
        self.salles = [
            Salle(0, [Incendie], [monitorA]),
            Salle(1, [FuiteDeGaz], [monitorB]),
            Salle(2, [FuiteDeGaz, SouciRefroidissement], [monitorA, monitorB]),
            Salle(3, [Incendie, FuiteDeGaz, SouciRefroidissement], [monitorA, monitorB])
        ]

    def create_random_event(self, room_number: int) -> Tuple[Anomalie, List[str]]:
        """Demande à une salle de créer une anomalie et retourne le résultat."""
        if 0 <= room_number < len(self.salles):
            return self.salles[room_number].creer_anomalie_aleatoire()
        else:
            return None, [f"Erreur: La salle {room_number} n'existe pas."]