# features/sound_manager.py
import pygame
from core.event_bus import EventBus
from core.anomalies import Anomalie
import config

class SoundManager:
    def __init__(self, event_bus: EventBus):
        pygame.mixer.init()
        self.event_bus = event_bus
        self.sounds = {
            asset_data["sound"]: pygame.mixer.Sound(f"assets/sounds/{asset_data['sound']}")
            for asset_data in config.ANOMALY_ASSETS.values()
        }
        self.sounds["ui_click.wav"] = pygame.mixer.Sound("assets/sounds/ui_click.wav")
        for sound in self.sounds.values():
            sound.set_volume(0.5)

        self.event_bus.subscribe('anomaly_created', self.on_anomaly_created)
        self.event_bus.subscribe('ui_button_clicked', self.on_button_clicked)

    def on_anomaly_created(self, anomalie: Anomalie):
        sound_name = config.ANOMALY_ASSETS[anomalie.name]["sound"]
        if sound_name in self.sounds:
            self.sounds[sound_name].play()

    def on_button_clicked(self, room_number: int):
        self.sounds["ui_click.wav"].play()