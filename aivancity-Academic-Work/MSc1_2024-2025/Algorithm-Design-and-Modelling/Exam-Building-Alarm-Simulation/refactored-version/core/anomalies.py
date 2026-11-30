# core/anomalies.py
from abc import ABC, abstractmethod

class Anomalie(ABC):
    def __init__(self, source: int, description: str):
        self.source = source
        self.description = description
        self.name = self.__class__.__name__

    @abstractmethod
    def __str__(self):
        pass

class Incendie(Anomalie):
    def __init__(self, source: int):
        super().__init__(source, "Détection d'un incendie")
    def __str__(self):
        return f"[ALERTE INCENDIE] {self.description} dans la salle {self.source}."

class FuiteDeGaz(Anomalie):
    def __init__(self, source: int):
        super().__init__(source, "Détection d'une fuite de gaz")
    def __str__(self):
        return f"[ALERTE GAZ] {self.description} dans la salle {self.source}."

class SouciRefroidissement(Anomalie):
    def __init__(self, source: int):
        super().__init__(source, "Détection d'un problème de refroidissement")
    def __str__(self):
        return f"[ALERTE TECHNIQUE] {self.description} dans la salle {self.source}."