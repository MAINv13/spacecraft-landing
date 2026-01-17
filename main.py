# ========================================
# ГЛАВНЫЙ ФАЙЛ ИГРЫ
# ========================================
import pygame
import sys
from constants import *
from physics import Spaceship
from graphics import draw_frame, generate_terrain
from ui import update_ui

# Инициализация Pygame
pygame.init()

# Создание окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Симулятор посадки космического корабля")
clock = pygame.time.Clock()

# Шрифты
font_small = pygame.font.Font(None, 18)
font_large = pygame.font.Font(None, 28)

# Генерация рельефа при старте
generate_terrain()

# Создаём корабль с Y-координатой
initial_y = HEIGHT - 180 - 70 - 600 * PIXELS_PER_METER
ship = Spaceship(WIDTH / 2, initial_y)

# Кадры анимаций
explosion_frame = -1
success_frame = -1

# ========================================
# ГЛАВНЫЙ ИГРОВОЙ ЦИКЛ
# ========================================
running = True
while running:
    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ПРОБЕЛ = перезапуск игры
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            generate_terrain()
            ship.reset()
            explosion_frame = -1
            success_frame = -1

    # Получаем состояние клавиш
    keys = pygame.key.get_pressed()
    # Обновляем физику корабля
    ship.update(keys)

    # ========================================
    # ОБРАБОТКА КРУШЕНИЯ
    # ========================================
    if ship.landed and ship.landing_status in ["КРУШЕНИЕ", "КРУШЕНИЕ (ВНЕ ЗОНЫ)"]:
        if explosion_frame == -1:
            explosion_frame = 0
        else:
            explosion_frame += 1

    # ========================================
    # ОБРАБОТКА УСПЕХА
    # ========================================
    if ship.landed and ship.landing_status in ["УСПЕХ", "ЖЁСТКАЯ ПОСАДКА"]:
        if success_frame == -1:
            success_frame = 0
        else:
            success_frame += 1

    # ========================================
    # ОТРИСОВКА
    # ========================================
    draw_frame(screen, ship, font_small, explosion_frame)
    update_ui(screen, ship, font_small, font_large)

    # ========================================
    # УВЕДОМЛЕНИЕ ОБ УСПЕХЕ
    # ========================================
    if success_frame >= 0:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        big_font = pygame.font.Font(None, 72)

        if ship.landing_status == "УСПЕХ":
            msg = "УСПЕШНАЯ ПОСАДКА!"
            color = (0, 255, 0)
        else:
            msg = "ЖЁСТКАЯ ПОСАДКА"
            color = (255, 255, 0)

        text = big_font.render(msg, True, color)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
        screen.blit(text, text_rect)

        flight_time = ship.flight_duration
        minutes = int(flight_time // 60)
        seconds = int(flight_time % 60)
        milliseconds = int((flight_time % 1) * 100)
        time_str = f"{minutes:02d}:{seconds:02d}.{milliseconds:02d}"

        # ✅ ИСПРАВЛЕНО: Используем сохранённую скорость
        landing_speed = ship.landing_speed

        stats_font = pygame.font.Font(None, 36)
        stats_lines = [
            f"Время полёта: {time_str}",
            f"Скорость посадки: {landing_speed:.1f} м/с",
            f"Угол: {abs(ship.angle):.1f}°",
            f"Тяга: {ship.thrust:.1f} кН"
        ]

        y_offset = HEIGHT // 2 - 20
        for line in stats_lines:
            stat_text = stats_font.render(line, True, WHITE)
            stat_rect = stat_text.get_rect(center=(WIDTH // 2, y_offset))
            screen.blit(stat_text, stat_rect)
            y_offset += 45

        hint_font = pygame.font.Font(None, 28)
        hint = hint_font.render("Нажмите ПРОБЕЛ для новой попытки", True, (200, 200, 200))
        hint_rect = hint.get_rect(center=(WIDTH // 2, HEIGHT - 60))
        screen.blit(hint, hint_rect)

    # ========================================
    # УВЕДОМЛЕНИЕ О КРУШЕНИИ
    # ========================================
    if explosion_frame >= 60:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        big_font = pygame.font.Font(None, 72)

        if ship.landing_status == "КРУШЕНИЕ (ВНЕ ЗОНЫ)":
            msg = "КРУШЕНИЕ!"
            subtitle = "Посадка вне зоны"
        else:
            msg = "КРУШЕНИЕ!"
            subtitle = "Слишком высокая скорость или угол"

        text = big_font.render(msg, True, (255, 50, 50))
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120))
        screen.blit(text, text_rect)

        subtitle_font = pygame.font.Font(None, 32)
        subtitle_text = subtitle_font.render(subtitle, True, (255, 150, 150))
        subtitle_rect = subtitle_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70))
        screen.blit(subtitle_text, subtitle_rect)

        flight_time = ship.flight_duration
        minutes = int(flight_time // 60)
        seconds = int(flight_time % 60)
        milliseconds = int((flight_time % 1) * 100)
        time_str = f"{minutes:02d}:{seconds:02d}.{milliseconds:02d}"

        # ✅ ИСПРАВЛЕНО: Используем сохранённую скорость
        landing_speed = ship.landing_speed

        stats_font = pygame.font.Font(None, 36)
        stats_lines = [
            f"Время полёта: {time_str}",
            f"Скорость: {landing_speed:.1f} м/с (макс 15)",
            f"Угол: {abs(ship.angle):.1f}° (макс 15)",
            f"Тяга: {ship.thrust:.1f} кН"
        ]

        y_offset = HEIGHT // 2
        for line in stats_lines:
            stat_text = stats_font.render(line, True, WHITE)
            stat_rect = stat_text.get_rect(center=(WIDTH // 2, y_offset))
            screen.blit(stat_text, stat_rect)
            y_offset += 45

        hint_font = pygame.font.Font(None, 28)
        hint = hint_font.render("Нажмите ПРОБЕЛ для новой попытки", True, (200, 200, 200))
        hint_rect = hint.get_rect(center=(WIDTH // 2, HEIGHT - 60))
        screen.blit(hint, hint_rect)

    # Обновление экрана
    pygame.display.flip()
    clock.tick(FPS)

# Выход
pygame.quit()
sys.exit()
