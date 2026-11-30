# config.py
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FONT_PATH = "assets/fonts/FiraCode-Regular.ttf"
APP_CAPTION = "Simulateur de Surveillance Avancé"
AUTO_EVENT_INTERVAL_SECONDS = 8.0

COLORS = {
    "bg": (20, 20, 40), "room": (70, 80, 120), "panel": (40, 50, 80),
    "highlight": (90, 100, 140), "text": (230, 230, 230), "flame": (255, 60, 20),
    "gas": (80, 220, 100), "cooling": (60, 160, 255),
}

ANOMALY_ASSETS = {
    "Incendie": {"icon": "flame.png", "sound": "alarm_fire.wav", "color": COLORS["flame"]},
    "FuiteDeGaz": {"icon": "gas.png", "sound": "alarm_gas.wav", "color": COLORS["gas"]},
    "SouciRefroidissement": {"icon": "cooling.png", "sound": "alarm_cooling.wav", "color": COLORS["cooling"]},
}