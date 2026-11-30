# features/visualizer.py
import pygame
import math
from typing import List
from core.event_bus import EventBus
from core.anomalies import Anomalie
import config

class Visualizer:
    def __init__(self, event_bus: EventBus):
        pygame.init()
        self.event_bus = event_bus
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption(config.APP_CAPTION)

        self.fonts = {
            "large": pygame.font.Font(config.FONT_PATH, int(config.SCREEN_HEIGHT / 20)),
            "medium": pygame.font.Font(config.FONT_PATH, int(config.SCREEN_HEIGHT / 32)),
            "small": pygame.font.Font(config.FONT_PATH, int(config.SCREEN_HEIGHT / 48)),
        }
        icon_size = int(config.SCREEN_HEIGHT / 12)
        self.icons = {
            name: pygame.transform.scale(pygame.image.load(f"assets/icons/{data['icon']}").convert_alpha(), (icon_size, icon_size))
            for name, data in config.ANOMALY_ASSETS.items()
        }

        self.event_logs: List[str] = ["Simulation initialisée. Système en attente."]
        self.memoire_moniteurB: List[Anomalie] = []
        self.room_visual_state = {}
        self._calculate_layout()

        self.event_bus.subscribe('log_message_created', self.on_log_message)
        self.event_bus.subscribe('monitor_b_memory_updated', self.on_memoire_b_update)
        self.event_bus.subscribe('anomaly_created', self.on_anomaly_created)

    def on_log_message(self, message: str):
        self.event_logs.insert(0, message)
        if len(self.event_logs) > 100:
            self.event_logs.pop()

    def on_memoire_b_update(self, memory: List[Anomalie]):
        self.memoire_moniteurB = memory

    def on_anomaly_created(self, anomalie: Anomalie):
        self.room_visual_state[anomalie.source] = {
            'pulse_timer': 0,
            'icon': self.icons[anomalie.name],
            'color': config.ANOMALY_ASSETS[anomalie.name]['color']
        }

    def _calculate_layout(self):
        margin = config.SCREEN_WIDTH * 0.02
        num_rooms = 4
        total_width = config.SCREEN_WIDTH * 0.5
        room_w = total_width / num_rooms
        room_h = room_w
        button_h = room_h * 0.25

        self.room_rects = [pygame.Rect(margin + i * room_w, config.SCREEN_HEIGHT * 0.1, room_w * 0.9, room_h) for i in range(num_rooms)]
        self.button_rects = [pygame.Rect(r.left, r.bottom + 15, r.width, button_h) for r in self.room_rects]

        log_y = self.button_rects[0].bottom + margin
        self.log_panel_rect = pygame.Rect(margin, log_y, total_width, config.SCREEN_HEIGHT - log_y - margin)

        right_panel_x = total_width + margin * 1.5
        self.monitor_panel_rect = pygame.Rect(right_panel_x, config.SCREEN_HEIGHT * 0.1, config.SCREEN_WIDTH - right_panel_x - margin, config.SCREEN_HEIGHT * 0.8)

    def update(self, dt: float):
        for state in self.room_visual_state.values():
            state['pulse_timer'] += dt * 5

    def draw_panel(self, rect: pygame.Rect, title: str, lines: List[str], line_color=config.COLORS['text']):
        pygame.draw.rect(self.screen, config.COLORS['panel'], rect, border_radius=15)
        title_surf = self.fonts['medium'].render(title, True, config.COLORS['text'])
        self.screen.blit(title_surf, rect.topleft + pygame.Vector2(20, 20))

        y_offset = 70
        for line in lines:
            if y_offset > rect.height - 30:
                break
            line_surf = self.fonts['small'].render(str(line), True, line_color)
            self.screen.blit(line_surf, rect.topleft + pygame.Vector2(20, y_offset))
            y_offset += self.fonts['small'].get_height()

    def draw(self):
        self.screen.fill(config.COLORS['bg'])

        for i, rect in enumerate(self.room_rects):
            state = self.room_visual_state.get(i)
            color = config.COLORS['room']
            if state:
                pulse = (math.sin(state['pulse_timer']) + 1) / 2
                base_color = pygame.Color(state['color'])
                highlight_color = base_color.lerp(pygame.Color('white'), 0.3)
                color = base_color.lerp(highlight_color, pulse)

            pygame.draw.rect(self.screen, color, rect, border_radius=15)
            pygame.draw.rect(self.screen, config.COLORS['text'], rect, 2, border_radius=15)

            text_surf = self.fonts['medium'].render(f"Salle {i}", True, config.COLORS['text'])
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))
            if state:
                self.screen.blit(state['icon'], state['icon'].get_rect(center=rect.center))

        mouse_pos = pygame.mouse.get_pos()
        for i, rect in enumerate(self.button_rects):
            color = config.COLORS['highlight'] if rect.collidepoint(mouse_pos) else config.COLORS['panel']
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            btn_text = self.fonts['small'].render("Créer Alerte", True, config.COLORS['text'])
            self.screen.blit(btn_text, btn_text.get_rect(center=rect.center))

        self.draw_panel(self.log_panel_rect, "Journal des Événements", self.event_logs)
        self.draw_panel(self.monitor_panel_rect, "Mémoire Moniteur B", self.memoire_moniteurB, config.COLORS['gas'])

        pygame.display.flip()

    def run(self, batiment):
        running = True
        clock = pygame.time.Clock()
        while running:
            dt = clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i, rect in enumerate(self.button_rects):
                        if rect.collidepoint(event.pos):
                            self.event_bus.post('ui_button_clicked', room_number=i)

            batiment.update(dt)
            self.update(dt)
            self.draw()

        pygame.quit()