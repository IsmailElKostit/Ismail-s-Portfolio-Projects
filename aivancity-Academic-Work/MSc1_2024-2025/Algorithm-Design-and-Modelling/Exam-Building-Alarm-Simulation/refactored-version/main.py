# main.py
import config
from core.event_bus import EventBus
from core.building import Batiment
from core.monitors import MoniteurA, MoniteurB
from features.sound_manager import SoundManager
from features.visualizer import Visualizer

def main():
    # 1. Créer le chef d'orchestre
    event_bus = EventBus()

    # 2. Initialiser les composants du système
    batiment = Batiment(event_bus, config.AUTO_EVENT_INTERVAL_SECONDS)
    MoniteurA(event_bus)
    MoniteurB(event_bus)
    SoundManager(event_bus)
    visualizer = Visualizer(event_bus)

    # 3. Lancer la boucle principale de l'application
    visualizer.run(batiment)

if __name__ == '__main__':
    main()