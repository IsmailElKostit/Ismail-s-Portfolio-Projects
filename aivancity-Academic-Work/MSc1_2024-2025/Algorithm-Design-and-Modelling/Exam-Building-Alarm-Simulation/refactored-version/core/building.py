# core/building.py
import random
from typing import List, Type
from .anomalies import Anomalie, Incendie, FuiteDeGaz, SouciRefroidissement
from .event_bus import EventBus

class Salle:
    def __init__(self, numero: int, anomalies_possibles: List[Type[Anomalie]], event_bus: EventBus):
        self.numero = numero
        self.anomalies_possibles = anomalies_possibles
        self.event_bus = event_bus

    def create_random_anomaly(self):
        if not self.anomalies_possibles:
            return
        anomaly_type = random.choice(self.anomalies_possibles)
        new_anomaly = anomaly_type(source=self.numero)
        self.event_bus.post('anomaly_created', anomalie=new_anomaly)

class Batiment:
    def __init__(self, event_bus: EventBus, auto_event_interval: float):
        self.event_bus = event_bus
        self.auto_event_interval = auto_event_interval
        self.auto_event_timer = 0
        self.salles = [
            Salle(0, [Incendie], event_bus),
            Salle(1, [FuiteDeGaz], event_bus),
            Salle(2, [FuiteDeGaz, SouciRefroidissement], event_bus),
            Salle(3, [Incendie, FuiteDeGaz, SouciRefroidissement], event_bus)
        ]
        self.event_bus.subscribe('ui_button_clicked', self.on_user_create_event)

    def on_user_create_event(self, room_number: int):
        if 0 <= room_number < len(self.salles):
            self.salles[room_number].create_random_anomaly()

    def update(self, dt: float):
        self.auto_event_timer += dt
        if self.auto_event_timer >= self.auto_event_interval:
            self.auto_event_timer = 0
            random_salle = random.choice(self.salles)
            self.event_bus.post('log_message_created', message=f"[AUTO] Tentative dans salle {random_salle.numero}...")
            random_salle.create_random_anomaly()