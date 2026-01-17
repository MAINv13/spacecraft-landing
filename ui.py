# ========================================
# ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ
# ========================================
import pygame
import math
from constants import *


def draw_indicator_bar(screen, x, y, width, height, value, max_value, label, safe_threshold, warning_threshold):
    """Рисует индикатор-полоску с цветовой индикацией"""
    pygame.draw.rect(screen, (40, 40, 40), (x, y, width, height))
    pygame.draw.rect(screen, (100, 100, 100), (x, y, width, height), 2)

    fill_width = min((abs(value) / max_value) * width, width)

    if abs(value) < safe_threshold:
        fill_color = GREEN
    elif abs(value) < warning_threshold:
        fill_color = YELLOW
    else:
        fill_color = RED

    pygame.draw.rect(screen, fill_color, (x, y, int(fill_width), height))

    font = pygame.font.Font(None, 18)
    text = font.render(label, True, WHITE)
    screen.blit(text, (x, y - 18))


def draw_arrow(screen, x, y, direction, color, size=8):
    """
    Рисует стрелку-треугольник
    direction: 'up', 'down', 'left', 'right', 'none'
    """
    if direction == 'up':
        # Треугольник вверх
        points = [(x, y - size), (x - size, y + size), (x + size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'down':
        # Треугольник вниз
        points = [(x, y + size), (x - size, y - size), (x + size, y - size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'left':
        # Треугольник влево
        points = [(x - size, y), (x + size, y - size), (x + size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'right':
        # Треугольник вправо
        points = [(x + size, y), (x - size, y - size), (x - size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'none':
        # Маленький кружок
        pygame.draw.circle(screen, color, (x, y), 4)


def get_velocity_info(value, axis):
    """
    Возвращает цвет и направление стрелки для скорости
    axis: 'x' или 'y'
    """
    if axis == 'x':
        # Горизонтальная скорость
        if abs(value) < 5:
            color = GREEN
        elif abs(value) < 15:
            color = YELLOW
        else:
            color = RED

        if value > 0.5:
            direction = 'right'
        elif value < -0.5:
            direction = 'left'
        else:
            direction = 'none'

    else:  # axis == 'y'
        # Вертикальная скорость
        if value < -0.5:
            # Движение вверх
            direction = 'up'
            if abs(value) < 5:
                color = GREEN
            elif abs(value) < 15:
                color = YELLOW
            else:
                color = (150, 150, 255)  # Голубой
        elif value > 0.5:
            # Падение вниз
            direction = 'down'
            if abs(value) < 5:
                color = GREEN
            elif abs(value) < 10:
                color = YELLOW
            else:
                color = RED
        else:
            # Почти неподвижен
            direction = 'none'
            color = GREEN

    return color, direction


def get_acceleration_info(value, axis):
    """
    Возвращает цвет и направление стрелки для ускорения
    axis: 'x' или 'y'
    """
    if axis == 'x':
        # Горизонтальное ускорение
        color = (150, 200, 255)  # Голубой

        if value > 0.5:
            direction = 'right'
        elif value < -0.5:
            direction = 'left'
        else:
            direction = 'none'

    else:  # axis == 'y'
        # Вертикальное ускорение
        if value < -0.5:
            # Ускорение вверх
            direction = 'up'
            color = (100, 255, 150)  # Зелёный
        elif value > 0.5:
            # Ускорение вниз
            direction = 'down'
            if abs(value) < 5:
                color = (150, 200, 255)  # Голубой
            elif abs(value) < 10:
                color = (255, 200, 100)  # Оранжевый
            else:
                color = (255, 150, 150)  # Красноватый
        else:
            direction = 'none'
            color = (200, 200, 255)

    return color, direction


def update_ui(screen, ship, font_small, font_large):
    """Отрисовка интерфейса пользователя"""

    # ========================================
    # ЗАГОЛОВОК
    # ========================================
    title = font_large.render("СИМУЛЯТОР ПОСАДКИ КОСМИЧЕСКОГО КОРАБЛЯ", True, GREEN)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

    # ========================================
    # ВРЕМЯ ПОЛЁТА
    # ========================================
    flight_time = ship.get_flight_time()
    minutes = int(flight_time // 60)
    seconds = int(flight_time % 60)
    milliseconds = int((flight_time % 1) * 10)

    time_text = font_large.render(f"ВРЕМЯ: {minutes:02d}:{seconds:02d}.{milliseconds}", True, (255, 255, 0))
    screen.blit(time_text, (WIDTH - time_text.get_width() - 20, 50))

    # ========================================
    # ВЫЧИСЛЯЕМ СКОРОСТИ
    # ========================================
    speed_x_pixels = ship.vx
    speed_y_pixels = ship.vy

    speed_x = speed_x_pixels / PIXELS_PER_METER
    speed_y = speed_y_pixels / PIXELS_PER_METER
    total_speed = math.sqrt(speed_x ** 2 + speed_y ** 2)

    # ========================================
    # ВЫЧИСЛЯЕМ УСКОРЕНИЯ
    # ========================================
    accel_x_pixels = ship.ax
    accel_y_pixels = ship.ay

    accel_x = accel_x_pixels / PIXELS_PER_METER
    accel_y = accel_y_pixels / PIXELS_PER_METER
    total_accel = math.sqrt(accel_x ** 2 + accel_y ** 2)

    # ========================================
    # ВЫСОТА
    # ========================================
    altitude = ship.get_altitude()

    # ========================================
    # КРИТИЧЕСКОЕ ПРЕДУПРЕЖДЕНИЕ
    # ========================================
    if not ship.landed and altitude < 100 and abs(speed_y) > 15:
        warning_surface = pygame.Surface((WIDTH, 100))
        warning_surface.set_alpha(180)
        warning_surface.fill((100, 20, 20))
        screen.blit(warning_surface, (0, HEIGHT // 2 - 50))

        pygame.draw.rect(screen, (255, 100, 100), (10, HEIGHT // 2 - 50, WIDTH - 20, 100), 3)

        big_font = pygame.font.Font(None, 42)
        warning_text = big_font.render("КРИТИЧЕСКАЯ СКОРОСТЬ!", True, (255, 220, 220))
        screen.blit(warning_text, (WIDTH // 2 - warning_text.get_width() // 2, HEIGHT // 2 - 30))

        hint_text = font_large.render(f"Скорость {round(abs(speed_y), 1)} м/с - Увеличьте тягу!", True, (255, 255, 150))
        screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, HEIGHT // 2 + 5))

    # ========================================
    # UI-ПАНЕЛЬ ВНИЗУ
    # ========================================
    panel_y = HEIGHT - 170
    panel_height = 170

    panel_surface = pygame.Surface((WIDTH, panel_height))
    panel_surface.set_alpha(230)
    panel_surface.fill((10, 15, 25))
    screen.blit(panel_surface, (0, panel_y))

    pygame.draw.line(screen, GREEN, (0, panel_y), (WIDTH, panel_y), 3)

    # ========================================
    # ОСНОВНЫЕ ПОКАЗАТЕЛИ
    # ========================================
    info_y = panel_y + 15

    # Высота
    alt_color = GREEN if altitude > 100 else (YELLOW if altitude > 50 else RED)
    alt_text = font_large.render(f"Высота: {max(0, int(altitude))} м", True, alt_color)
    screen.blit(alt_text, (20, info_y))

    # ========================================
    # ДАННЫЕ О СКОРОСТЯХ (левая колонка) + СТРЕЛКИ
    # ========================================
    velocity_y = info_y + 35

    # Скорость по X
    vx_color, vx_direction = get_velocity_info(speed_x, 'x')
    draw_arrow(screen, 35, velocity_y + 7, vx_direction, vx_color)
    vx_text = font_small.render(f"Скорость X: {speed_x:+.2f} м/с", True, vx_color)
    screen.blit(vx_text, (50, velocity_y))

    # Скорость по Y
    vy_color, vy_direction = get_velocity_info(speed_y, 'y')
    draw_arrow(screen, 35, velocity_y + 27, vy_direction, vy_color)
    vy_text = font_small.render(f"Скорость Y: {speed_y:+.2f} м/с", True, vy_color)
    screen.blit(vy_text, (50, velocity_y + 20))

    # Общая скорость
    total_speed_color = GREEN if total_speed < 10 else (YELLOW if total_speed < 20 else RED)
    total_text = font_small.render(f"Общая скорость: {total_speed:.2f} м/с", True, total_speed_color)
    screen.blit(total_text, (50, velocity_y + 40))

    # ========================================
    # ДАННЫЕ ОБ УСКОРЕНИЯХ (правая колонка) + СТРЕЛКИ
    # ========================================
    accel_x_start = 310

    # Ускорение по X
    ax_color, ax_direction = get_acceleration_info(accel_x, 'x')
    draw_arrow(screen, accel_x_start + 15, velocity_y + 7, ax_direction, ax_color, size=7)
    ax_text = font_small.render(f"Ускорение X: {accel_x:+.2f} м/с²", True, ax_color)
    screen.blit(ax_text, (accel_x_start + 30, velocity_y))

    # Ускорение по Y
    ay_color, ay_direction = get_acceleration_info(accel_y, 'y')
    draw_arrow(screen, accel_x_start + 15, velocity_y + 27, ay_direction, ay_color, size=7)
    ay_text = font_small.render(f"Ускорение Y: {accel_y:+.2f} м/с²", True, ay_color)
    screen.blit(ay_text, (accel_x_start + 30, velocity_y + 20))

    # Общее ускорение
    total_accel_color = (100, 180, 255)
    total_accel_text = font_small.render(f"Общее ускорение: {total_accel:.2f} м/с²", True, total_accel_color)
    screen.blit(total_accel_text, (accel_x_start + 30, velocity_y + 40))

    # ========================================
    # ИНДИКАТОРЫ
    # ========================================
    indicators_y = velocity_y + 70

    angle_abs = abs(ship.angle)
    angle_color = GREEN if angle_abs < 5 else (YELLOW if angle_abs < 15 else RED)
    angle_text = font_small.render(f"Угол: {round(ship.angle, 1)}°", True, angle_color)
    screen.blit(angle_text, (20, indicators_y))

    draw_indicator_bar(screen, 180, indicators_y + 2, 150, 15, angle_abs, 30, "", 5, 15)

    if not ship.landed and angle_abs >= 10 and altitude < 300:
        warn = font_small.render("! ВЫРАВНИВАЙТЕ!", True, RED)
        screen.blit(warn, (340, indicators_y))

    thrust_text = font_small.render(f"Тяга: {round(ship.thrust, 2)} кН", True, GREEN)
    screen.blit(thrust_text, (20, indicators_y + 25))

    direction_text = font_small.render(f"Направление: ({ship.direction_x:.2f}, {ship.direction_y:.2f})", True,
                                       (200, 150, 255))
    screen.blit(direction_text, (280, indicators_y + 25))

    # ========================================
    # СТАТУС ПОСАДКИ
    # ========================================
    status_text = font_large.render(ship.landing_status, True, ship.status_color)
    screen.blit(status_text, (WIDTH - status_text.get_width() - 30, info_y + 10))
