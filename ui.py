# ========================================
# ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ
# ========================================
import pygame
from constants import *


def draw_indicator_bar(screen, x, y, width, height, value, max_value, label, safe_threshold, warning_threshold):
    """
    Рисует индикатор-полоску с цветовой индикацией
    Зелёный = безопасно, жёлтый = внимание, красный = опасно
    """
    # Фон индикатора
    pygame.draw.rect(screen, (40, 40, 40), (x, y, width, height))
    pygame.draw.rect(screen, (100, 100, 100), (x, y, width, height), 2)

    # Заполнение индикатора
    fill_width = min((abs(value) / max_value) * width, width)

    # Цвет в зависимости от значения
    if abs(value) < safe_threshold:
        fill_color = GREEN
    elif abs(value) < warning_threshold:
        fill_color = YELLOW
    else:
        fill_color = RED

    pygame.draw.rect(screen, fill_color, (x, y, int(fill_width), height))

    # Подпись
    font = pygame.font.Font(None, 18)
    text = font.render(label, True, WHITE)
    screen.blit(text, (x, y - 18))


def update_ui(screen, ship, font_small, font_large):
    """Отрисовка интерфейса пользователя"""

    # ========================================
    # ЗАГОЛОВОК (вверху по центру)
    # ========================================
    title = font_large.render("СИМУЛЯТОР ПОСАДКИ КОСМИЧЕСКОГО КОРАБЛЯ", True, GREEN)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

    # ========================================
    # ВРЕМЯ ПОЛЁТА (правый верхний угол)
    # ========================================
    flight_time = ship.get_flight_time()
    minutes = int(flight_time // 60)
    seconds = int(flight_time % 60)
    milliseconds = int((flight_time % 1) * 10)

    time_text = font_large.render(f"ВРЕМЯ: {minutes:02d}:{seconds:02d}.{milliseconds}", True, (255, 255, 0))
    screen.blit(time_text, (WIDTH - time_text.get_width() - 20, 50))

    # ========================================
    # КРИТИЧЕСКОЕ ПРЕДУПРЕЖДЕНИЕ (при опасной скорости)
    # ========================================
    speed = abs(ship.vy)
    if not ship.landed and ship.altitude < 100 and speed > 15:
        # Полупрозрачный красный фон
        warning_surface = pygame.Surface((WIDTH, 100))
        warning_surface.set_alpha(180)
        warning_surface.fill((100, 20, 20))
        screen.blit(warning_surface, (0, HEIGHT // 2 - 50))

        pygame.draw.rect(screen, (255, 100, 100), (10, HEIGHT // 2 - 50, WIDTH - 20, 100), 3)

        big_font = pygame.font.Font(None, 42)
        warning_text = big_font.render("КРИТИЧЕСКАЯ СКОРОСТЬ!", True, (255, 220, 220))
        screen.blit(warning_text, (WIDTH // 2 - warning_text.get_width() // 2, HEIGHT // 2 - 30))

        hint_text = font_large.render(f"Скорость {round(speed, 1)} м/с - Увеличьте тягу!", True, (255, 255, 150))
        screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, HEIGHT // 2 + 5))

    # ========================================
    # UI-ПАНЕЛЬ ВНИЗУ
    # ========================================
    panel_y = HEIGHT - 120
    panel_height = 120

    # Полупрозрачная чёрная панель
    panel_surface = pygame.Surface((WIDTH, panel_height))
    panel_surface.set_alpha(230)
    panel_surface.fill((10, 15, 25))
    screen.blit(panel_surface, (0, panel_y))

    # Зелёная линия сверху панели
    pygame.draw.line(screen, GREEN, (0, panel_y), (WIDTH, panel_y), 3)

    # ========================================
    # ОСНОВНЫЕ ПОКАЗАТЕЛИ
    # ========================================
    info_y = panel_y + 15

    # Высота (цвет зависит от высоты)
    alt_color = GREEN if ship.altitude > 100 else (YELLOW if ship.altitude > 50 else RED)
    alt_text = font_large.render(f"Высота: {max(0, int(ship.altitude))} м", True, alt_color)
    screen.blit(alt_text, (20, info_y))

    # ========================================
    # ИНДИКАТОРЫ (скорость, угол, тяга)
    # ========================================
    indicators_y = info_y + 35

    # Скорость падения
    speed_color = GREEN if speed < 5 else (YELLOW if speed < 10 else RED)
    speed_text = font_small.render(f"Скорость: {round(ship.vy, 1)} м/с", True, speed_color)
    screen.blit(speed_text, (20, indicators_y))

    draw_indicator_bar(screen, 180, indicators_y + 2, 150, 15, speed, 20, "", 5, 10)

    # Предупреждения для скорости
    if not ship.landed:
        if speed >= 15 and ship.altitude < 100:
            warn = font_small.render("! ОПАСНО!", True, RED)
            screen.blit(warn, (340, indicators_y))
        elif speed >= 10 and ship.altitude < 300:
            warn = font_small.render("! ВНИМАНИЕ!", True, YELLOW)
            screen.blit(warn, (340, indicators_y))

    # Угол наклона
    angle_abs = abs(ship.angle)
    angle_color = GREEN if angle_abs < 5 else (YELLOW if angle_abs < 15 else RED)
    angle_text = font_small.render(f"Угол: {round(ship.angle, 1)}°", True, angle_color)
    screen.blit(angle_text, (20, indicators_y + 25))

    draw_indicator_bar(screen, 180, indicators_y + 27, 150, 15, angle_abs, 30, "", 5, 15)

    # Предупреждение для угла
    if not ship.landed and angle_abs >= 10 and ship.altitude < 300:
        warn = font_small.render("! ВЫРАВНИВАЙТЕ!", True, RED)
        screen.blit(warn, (340, indicators_y + 25))

    # Тяга
    thrust_text = font_small.render(f"Тяга: {round(ship.thrust, 2)} кН", True, GREEN)
    screen.blit(thrust_text, (20, indicators_y + 50))

    # Смещение от центра
    offset = int((ship.x - WIDTH / 2) / PIXELS_PER_METER)
    offset_text = font_small.render(f"Смещение: {offset} м", True, GREEN)
    screen.blit(offset_text, (250, indicators_y + 50))

    # ========================================
    # СТАТУС ПОСАДКИ (правый угол)
    # ========================================
    status_text = font_large.render(ship.landing_status, True, ship.status_color)
    screen.blit(status_text, (WIDTH - status_text.get_width() - 30, info_y + 10))
