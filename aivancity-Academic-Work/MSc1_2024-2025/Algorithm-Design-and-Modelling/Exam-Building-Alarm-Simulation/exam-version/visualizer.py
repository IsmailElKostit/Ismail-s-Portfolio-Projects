# visualizer.py (Version 3 avec guide visuel et corrections)
import pygame
from typing import List

# Importations de notre logique
from building import Batiment
from monitors import MoniteurA, MoniteurB
from anomalies import Incendie, FuiteDeGaz, SouciRefroidissement

# --- MODIFIEZ LA RÉSOLUTION ICI ---
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720

# --- Constantes de couleurs ---
BG_COLOR = (20, 20, 40)  # Bleu nuit
ROOM_COLOR = (70, 80, 120)  # Gris-bleu
FIRE_COLOR = (255, 60, 20)  # Rouge-orange
GAS_COLOR = (80, 220, 100)  # Vert vif
COOLING_COLOR = (60, 160, 255)  # Bleu clair
TEXT_COLOR = (230, 230, 230)  # Blanc cassé
PANEL_COLOR = (40, 50, 80)  # Bleu foncé
HIGHLIGHT_COLOR = (90, 100, 140)  # Couleur de survol pour les boutons


class Visualizer:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Simulateur d'Anomalies de Bâtiment")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

        self.font_large = pygame.font.SysFont('Consolas', int(SCREEN_HEIGHT / 24))
        self.font_medium = pygame.font.SysFont('Consolas', int(SCREEN_HEIGHT / 36), bold=True)
        self.font_small = pygame.font.SysFont('Consolas', int(SCREEN_HEIGHT / 45))
        self.font_xsmall = pygame.font.SysFont('Consolas', int(SCREEN_HEIGHT / 55))

        self.monitorA = MoniteurA()
        self.monitorB = MoniteurB()
        self.batiment = Batiment(self.monitorA, self.monitorB)

        self.room_states = [ROOM_COLOR for _ in range(4)]
        self.event_logs: List[str] = ["Simulation démarrée. Bienvenue !"]
        self.hovered_button = None

        self._calculate_layout()

    def _calculate_layout(self):
        """Calcule la position et la taille de tous les éléments graphiques."""
        margin = SCREEN_WIDTH * 0.03
        num_rooms = 4
        left_panel_width = SCREEN_WIDTH * 0.55

        spacing = left_panel_width * 0.05
        room_width = (left_panel_width - (num_rooms + 1) * spacing) / num_rooms
        room_height = room_width
        button_height = room_height * 0.3

        start_y_rooms = SCREEN_HEIGHT * 0.15
        start_y_buttons = start_y_rooms + room_height + spacing * 0.3

        self.room_rects = [pygame.Rect(spacing + i * (room_width + spacing), start_y_rooms, room_width, room_height) for
                           i in range(num_rooms)]
        self.button_rects = [
            pygame.Rect(spacing + i * (room_width + spacing), start_y_buttons, room_width, button_height) for i in
            range(num_rooms)]

        panel_y_start = start_y_buttons + button_height + margin
        panel_height = SCREEN_HEIGHT - panel_y_start - margin
        self.log_panel_rect = pygame.Rect(spacing, panel_y_start, left_panel_width - spacing, panel_height)

        right_panel_x = left_panel_width + spacing
        right_panel_width = SCREEN_WIDTH - right_panel_x - spacing

        self.info_panel_rect = pygame.Rect(right_panel_x, start_y_rooms, right_panel_width, SCREEN_HEIGHT * 0.4)

        monitor_panel_y = self.info_panel_rect.bottom + margin
        self.monitor_panel_rect = pygame.Rect(right_panel_x, monitor_panel_y, right_panel_width,
                                              SCREEN_HEIGHT - monitor_panel_y - margin)

    def run(self):
        """Boucle principale de la simulation."""
        running = True
        clock = pygame.time.Clock()
        while running:
            mouse_pos = pygame.mouse.get_pos()
            self.hovered_button = None
            for i, rect in enumerate(self.button_rects):
                if rect.collidepoint(mouse_pos):
                    self.hovered_button = i

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
            self.draw()
            clock.tick(60)
        pygame.quit()

    def handle_click(self, mouse_pos):
        """Gère les clics de la souris sur les boutons."""
        for i, rect in enumerate(self.button_rects):
            if rect.collidepoint(mouse_pos):
                self.add_log(f"-> Clic sur salle {i}...")
                anomalie, logs = self.batiment.create_random_event(i)
                if anomalie:
                    self.add_log(f"ÉVÉNEMENT: {anomalie}")
                    if isinstance(anomalie, Incendie):
                        self.room_states[i] = FIRE_COLOR
                    elif isinstance(anomalie, FuiteDeGaz):
                        self.room_states[i] = GAS_COLOR
                    elif isinstance(anomalie, SouciRefroidissement):
                        self.room_states[i] = COOLING_COLOR
                for log in logs: self.add_log(log)

    def add_log(self, message: str):
        """Ajoute un message au journal d'événements (les plus récents en haut)."""
        self.event_logs.insert(0, message)
        if len(self.event_logs) > 50: self.event_logs.pop()

    def draw_text(self, text, font, color, surface, x, y, center=False):
        """Fonction utilitaire pour dessiner une seule ligne de texte."""
        text_obj = font.render(text, True, color)
        text_rect = text_obj.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        surface.blit(text_obj, text_rect)

    def draw_wrapped_text(self, surface: pygame.Surface, text: str, rect: pygame.Rect, font: pygame.font.Font,
                          color: tuple):
        """Dessine du texte avec retour à la ligne automatique à l'intérieur d'un rectangle."""
        words = text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            # Si le mot lui-même est plus large que le conteneur, on le coupe
            while font.size(word)[0] > rect.width:
                # Trouve le point de césure
                for i in range(len(word), 0, -1):
                    if font.size(word[:i])[0] <= rect.width:
                        lines.append(word[:i])
                        word = word[i:]
                        break

            test_line = current_line + word + " "
            if font.size(test_line)[0] <= rect.width:
                current_line = test_line
            else:
                lines.append(current_line.strip())
                current_line = word + " "
        lines.append(current_line.strip())

        y = rect.top
        for line in lines:
            self.draw_text(line, font, color, surface, rect.left, y)
            y += font.get_height()

    def draw(self):
        """Dessine tous les éléments à l'écran."""
        self.screen.fill(BG_COLOR)
        self.draw_text("Système de Surveillance", self.font_large, TEXT_COLOR, self.screen,
                       self.screen.get_rect().centerx, SCREEN_HEIGHT * 0.05, center=True)

        # Salles et boutons
        for i, rect in enumerate(self.room_rects):
            pygame.draw.rect(self.screen, self.room_states[i], rect, border_radius=15)
            pygame.draw.rect(self.screen, TEXT_COLOR, rect, 2, border_radius=15)
            self.draw_text(f"Salle {i}", self.font_medium, TEXT_COLOR, self.screen, rect.centerx, rect.centery,
                           center=True)

        for i, rect in enumerate(self.button_rects):
            color = HIGHLIGHT_COLOR if i == self.hovered_button else PANEL_COLOR
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            self.draw_text("Créer Événement", self.font_small, TEXT_COLOR, self.screen, rect.centerx, rect.centery,
                           center=True)

        # Panneau des logs avec texte ajusté
        pygame.draw.rect(self.screen, PANEL_COLOR, self.log_panel_rect, border_radius=10)
        self.draw_text("Journal des Événements", self.font_medium, TEXT_COLOR, self.screen, self.log_panel_rect.x + 20,
                       self.log_panel_rect.y + 15)
        log_text_area = self.log_panel_rect.inflate(-40, -80)
        log_text_area.top = self.log_panel_rect.y + 60
        full_log_text = "\n".join(self.event_logs)
        self.draw_wrapped_text(self.screen, full_log_text, log_text_area, self.font_small, TEXT_COLOR)

        # Panneau d'instructions et légende
        pygame.draw.rect(self.screen, PANEL_COLOR, self.info_panel_rect, border_radius=10)
        self.draw_text("Guide d'Utilisation", self.font_medium, TEXT_COLOR, self.screen, self.info_panel_rect.x + 20,
                       self.info_panel_rect.y + 15)

        instructions = [
            "1. Cliquez sur un bouton 'Créer Événement' pour",
            "   simuler une alerte dans la salle.",
            "2. Observez les changements de couleur et le journal.",
            "",
            "Légende des couleurs :"
        ]
        y_offset = self.info_panel_rect.y + 60
        for line in instructions:
            self.draw_text(line, self.font_small, TEXT_COLOR, self.screen, self.info_panel_rect.x + 30, y_offset)
            y_offset += self.font_small.get_height()

        legend_items = [("Incendie", FIRE_COLOR), ("Fuite de Gaz", GAS_COLOR), ("Refroidissement", COOLING_COLOR)]
        y_offset += 10
        for text, color in legend_items:
            pygame.draw.rect(self.screen, color, (self.info_panel_rect.x + 40, y_offset, 25, 25), border_radius=5)
            self.draw_text(text, self.font_small, color, self.screen, self.info_panel_rect.x + 80, y_offset + 12,
                           center=False)
            y_offset += self.font_small.get_height() + 10

        # Panneau Moniteur B avec texte ajusté
        pygame.draw.rect(self.screen, PANEL_COLOR, self.monitor_panel_rect, border_radius=10)
        self.draw_text("Mémoire Moniteur B (Gaz)", self.font_medium, TEXT_COLOR, self.screen,
                       self.monitor_panel_rect.x + 20, self.monitor_panel_rect.y + 15)
        history_text_area = self.monitor_panel_rect.inflate(-40, -80)
        history_text_area.top = self.monitor_panel_rect.y + 60
        full_history = "\n".join([f"- {item}" for item in self.monitorB._incidents_memoire])
        self.draw_wrapped_text(self.screen, full_history, history_text_area, self.font_xsmall, GAS_COLOR)

        pygame.display.flip()