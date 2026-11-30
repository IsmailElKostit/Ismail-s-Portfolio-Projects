# core/monitors.py
from abc import ABC, abstractmethod, ABCMeta
from typing import List
from .anomalies import Anomalie, Incendie, FuiteDeGaz, SouciRefroidissement
from .event_bus import EventBus

class SingletonABCMeta(ABCMeta):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Moniteur(ABC, metaclass=SingletonABCMeta):
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.event_bus.subscribe('anomaly_created', self.on_anomaly_created)

    @abstractmethod
    def on_anomaly_created(self, anomalie: Anomalie):
        pass

class MoniteurA(Moniteur):
    def on_anomaly_created(self, anomalie: Anomalie):
        if isinstance(anomalie, (Incendie, SouciRefroidissement)):
            message = f"Moniteur A: Anomalie traitée -> {anomalie}"
            self.event_bus.post('log_message_created', message=message)

class MoniteurB(Moniteur):
    def __init__(self, event_bus: EventBus):
        super().__init__(event_bus)
        self.incidents_memoire: List[Anomalie] = []

    def on_anomaly_created(self, anomalie: Anomalie):
        if isinstance(anomalie, FuiteDeGaz):
            message = f"Moniteur B: Enregistrement -> {anomalie}"
            self.incidents_memoire.append(anomalie)
            self.event_bus.post('log_message_created', message=message)
            self.event_bus.post('monitor_b_memory_updated', memory=self.incidents_memoire)