# ========================================
# ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ
# ========================================
import pygame
import math
from constants import *


def draw_indicator_bar(screen, x, y, width, height, value, max_value, label,
                       safe_threshold, warning_threshold):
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


def draw_angle_indicator(screen, x, y, angle, radius=30):
    """Рисует круговой индикатор угла со стрелкой"""
    angle_abs = abs(angle)
    if angle_abs < 5:
        color = GREEN
    elif angle_abs < 15:
        color = YELLOW
    else:
        color = RED

    pygame.draw.circle(screen, (100, 100, 100), (x, y), radius, 2)
    pygame.draw.circle(screen, (150, 150, 150), (x, y), 3)

    pygame.draw.line(screen, (80, 80, 80), (x, y - radius), (x, y - radius + 5), 2)
    pygame.draw.line(screen, (80, 80, 80), (x + radius - 5, y), (x + radius, y), 2)
    pygame.draw.line(screen, (80, 80, 80), (x - radius, y), (x - radius + 5, y), 2)

    angle_rad = math.radians(angle)
    arrow_length = radius - 5
    arrow_x = x + arrow_length * math.sin(angle_rad)
    arrow_y = y - arrow_length * math.cos(angle_rad)

    pygame.draw.line(screen, color, (x, y), (int(arrow_x), int(arrow_y)), 3)

    arrow_tip_length = 8
    tip_base_x = arrow_x - arrow_tip_length * math.sin(angle_rad)
    tip_base_y = arrow_y + arrow_tip_length * math.cos(angle_rad)

    perp_x = arrow_tip_length * 0.4 * math.cos(angle_rad)
    perp_y = arrow_tip_length * 0.4 * math.sin(angle_rad)

    triangle_points = [
        (int(arrow_x), int(arrow_y)),
        (int(tip_base_x + perp_x), int(tip_base_y + perp_y)),
        (int(tip_base_x - perp_x), int(tip_base_y - perp_y))
    ]
    pygame.draw.polygon(screen, color, triangle_points)

    return color


def draw_arrow(screen, x, y, direction, color, size=8):
    """Рисует стрелку-треугольник"""
    if direction == 'up':
        points = [(x, y - size), (x - size, y + size), (x + size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'down':
        points = [(x, y + size), (x - size, y - size), (x + size, y - size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'left':
        points = [(x - size, y), (x + size, y - size), (x + size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'right':
        points = [(x + size, y), (x - size, y - size), (x - size, y + size)]
        pygame.draw.polygon(screen, color, points)
    elif direction == 'none':
        pygame.draw.circle(screen, color, (x, y), 4)


def get_velocity_info(value, axis):
    """Возвращает цвет и направление стрелки для скорости"""
    if axis == 'x':
        if abs(value) < 5:
            color = GREEN
        elif abs(value) < 15:
            color = YELLOW
        else:
            color = RED

        if value == 0.0:
            direction = 'none'
        elif value > 0:
            direction = 'right'
        else:
            direction = 'left'

    else:  # axis == 'y'
        if value == 0.0:
            direction = 'none'
            color = GREEN
        elif value < 0:
            direction = 'up'
            if abs(value) < 5:
                color = GREEN
            elif abs(value) < 15:
                color = YELLOW
            else:
                color = (150, 150, 255)
        else:
            direction = 'down'
            if abs(value) < 5:
                color = GREEN
            elif abs(value) < 10:
                color = YELLOW
            else:
                color = RED

    return color, direction


def get_acceleration_info(value, axis):
    """Возвращает цвет и направление стрелки для ускорения"""
    if axis == 'x':
        color = (150, 200, 255)

        if value == 0.0:
            direction = 'none'
        elif value > 0:
            direction = 'right'
        else:
            direction = 'left'

    else:  # axis == 'y'
        if value == 0.0:
            direction = 'none'
            color = (200, 200, 255)
        elif value < 0:
            direction = 'up'
            color = (100, 255, 150)
        else:
            direction = 'down'
            if abs(value) < 5:
                color = (150, 200, 255)
            elif abs(value) < 10:
                color = (255, 200, 100)
            else:
                color = (255, 150, 150)

    return color, direction


def draw_fuel_gauge(screen, x, y, fuel, max_fuel, width=250, height=35):
    """Рисует индикатор топлива с литрами и процентами"""
    fuel_percent = (fuel / max_fuel) * 100

    if fuel_percent > 50:
        bar_color = GREEN
        text_color = GREEN
    elif fuel_percent > 20:
        bar_color = YELLOW
        text_color = YELLOW
    else:
        bar_color = RED
        text_color = RED

    pygame.draw.rect(screen, (40, 40, 40), (x, y, width, height))
    pygame.draw.rect(screen, (100, 100, 100), (x, y, width, height), 2)

    fill_width = int((fuel / max_fuel) * width)
    pygame.draw.rect(screen, bar_color, (x, y, fill_width, height))

    font = pygame.font.Font(None, 22)
    text = font.render(f"ТОПЛИВО: {fuel:.0f}л ({fuel_percent:.0f}%)", True, WHITE)
    text_rect = text.get_rect(center=(x + width // 2, y + height // 2))
    screen.blit(text, text_rect)

    if fuel_percent < 20 and int(pygame.time.get_ticks() / 300) % 2 == 0:
        warning_font = pygame.font.Font(None, 18)
        warning = warning_font.render("! НИЗКИЙ УРОВЕНЬ !", True, RED)
        screen.blit(warning, (x + width // 2 - warning.get_width() // 2, y - 22))


def draw_thrust_icon(screen, x, y, thrust_level, color):
    """Рисует графический индикатор тяги в виде треугольников"""
    icon_size = 12

    if thrust_level <= 0:
        pygame.draw.circle(screen, color, (x + icon_size // 2, y + icon_size // 2), icon_size // 2, 2)
    elif thrust_level <= 6:
        points = [
            (x + icon_size // 2, y),
            (x, y + icon_size),
            (x + icon_size, y + icon_size)
        ]
        pygame.draw.polygon(screen, color, points)
    elif thrust_level <= 12:
        points1 = [
            (x + icon_size // 2, y),
            (x, y + icon_size // 2),
            (x + icon_size, y + icon_size // 2)
        ]
        pygame.draw.polygon(screen, color, points1)
        points2 = [
            (x + icon_size // 2, y + icon_size // 2 + 2),
            (x, y + icon_size + 2),
            (x + icon_size, y + icon_size + 2)
        ]
        pygame.draw.polygon(screen, color, points2)
    else:
        for i in range(3):
            offset = i * (icon_size // 2 + 2)
            points = [
                (x + icon_size // 2, y + offset),
                (x, y + icon_size // 3 + offset),
                (x + icon_size, y + icon_size // 3 + offset)
            ]
            pygame.draw.polygon(screen, color, points)


def update_ui(screen, ship, font_small, font_large, frame):
    """Отрисовка интерфейса пользователя"""

    # ЗАГОЛОВОК
    title = font_large.render("СИМУЛЯТОР ПОСАДКИ КОСМИЧЕСКОГО КОРАБЛЯ", True, GREEN)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

    # ВРЕМЯ ПОЛЁТА
    flight_time = ship.get_flight_time()
    minutes = int(flight_time // 60)
    seconds = int(flight_time % 60)
    milliseconds = int((flight_time % 1) * 10)

    time_text = font_large.render(f"ВРЕМЯ: {minutes:02d}:{seconds:02d}.{milliseconds}",
                                  True, (255, 255, 0))
    screen.blit(time_text, (WIDTH - time_text.get_width() - 20, 50))

    # РЕЖИМ УПРАВЛЕНИЯ
    mode_y = 50
    if ship.control_mode == "auto":
        mode_text = font_large.render("РЕЖИМ: АВТОПИЛОТ", True, (100, 255, 100))
    else:
        mode_text = font_large.render("РЕЖИМ: РУЧНОЙ", True, (100, 150, 255))

    screen.blit(mode_text, (20, mode_y))

    # ВИЗУАЛИЗАЦИЯ ДЕЙСТВИЙ (левый верхний угол)
    if ship.action_display_timer > 0:
        action_x = 20
        action_y = 85
        action_font = pygame.font.Font(None, 24)

        if ship.last_thrust_change == "up":
            arrow_x = action_x
            arrow_y = action_y + 5
            points = [(arrow_x + 8, arrow_y), (arrow_x + 4, arrow_y + 8), (arrow_x + 12, arrow_y + 8)]
            pygame.draw.polygon(screen, (100, 255, 100), points)

            action_text = action_font.render("ТЯГА +", True, (100, 255, 100))
            screen.blit(action_text, (action_x + 20, action_y))

        elif ship.last_thrust_change == "down":
            arrow_x = action_x
            arrow_y = action_y + 3
            points = [(arrow_x + 8, arrow_y + 8), (arrow_x + 4, arrow_y), (arrow_x + 12, arrow_y)]
            pygame.draw.polygon(screen, (255, 200, 100), points)

            action_text = action_font.render("ТЯГА -", True, (255, 200, 100))
            screen.blit(action_text, (action_x + 20, action_y))

        if ship.last_angle_change == "left":
            arrow_x = action_x + 5
            arrow_y = action_y + 28
            points = [(arrow_x, arrow_y + 5), (arrow_x + 8, arrow_y + 1), (arrow_x + 8, arrow_y + 9)]
            pygame.draw.polygon(screen, (150, 200, 255), points)

            action_text = action_font.render("ПОВОРОТ", True, (150, 200, 255))
            screen.blit(action_text, (action_x + 20, action_y + 25))

        elif ship.last_angle_change == "right":
            arrow_x = action_x + 5
            arrow_y = action_y + 28
            points = [(arrow_x + 8, arrow_y + 5), (arrow_x, arrow_y + 1), (arrow_x, arrow_y + 9)]
            pygame.draw.polygon(screen, (150, 200, 255), points)

            action_text = action_font.render("ПОВОРОТ", True, (150, 200, 255))
            screen.blit(action_text, (action_x + 20, action_y + 25))

    # ВЫЧИСЛЯЕМ СКОРОСТИ
    speed_x = ship.vx / PIXELS_PER_METER
    speed_y = ship.vy / PIXELS_PER_METER
    total_speed = math.sqrt(speed_x ** 2 + speed_y ** 2)

    # ВЫЧИСЛЯЕМ УСКОРЕНИЯ
    accel_x = ship.ax / PIXELS_PER_METER
    accel_y = ship.ay / PIXELS_PER_METER
    total_accel = math.sqrt(accel_x ** 2 + accel_y ** 2)

    # ВЫСОТА И МАССА
    altitude = ship.get_altitude()
    current_mass = ship.get_mass()

    # УВЕДОМЛЕНИЯ О СКОРОСТИ (при высоте < 100)
    if not ship.landed and altitude < 100:
        if total_speed > 15:
            bg_color = (100, 20, 20)
            border_color = (255, 100, 100)
            text_color = (255, 220, 220)
            speed_color = (255, 100, 100)
            message = "КРИТИЧЕСКАЯ СКОРОСТЬ!"
            alpha = 180
        elif total_speed > 10:
            bg_color = (80, 70, 20)
            border_color = (255, 200, 100)
            text_color = (255, 255, 150)
            speed_color = (255, 200, 100)
            message = "Высокая скорость"
            alpha = 150
        else:
            bg_color = (20, 80, 20)
            border_color = (100, 255, 100)
            text_color = (220, 255, 220)
            speed_color = (100, 255, 100)
            message = "Хорошая скорость"
            alpha = 150

        panel_height = 100
        warning_surface = pygame.Surface((WIDTH, panel_height))
        warning_surface.set_alpha(alpha)
        warning_surface.fill(bg_color)
        screen.blit(warning_surface, (0, HEIGHT // 2 - 50))

        pygame.draw.rect(screen, border_color, (10, HEIGHT // 2 - 50, WIDTH - 20, panel_height), 3)

        medium_font = pygame.font.Font(None, 36)
        warning_text = medium_font.render(message, True, text_color)
        screen.blit(warning_text, (WIDTH // 2 - warning_text.get_width() // 2, HEIGHT // 2 - 35))

        big_font = pygame.font.Font(None, 52)
        speed_text = big_font.render(f"{round(total_speed, 1)} м/с", True, speed_color)
        screen.blit(speed_text, (WIDTH // 2 - speed_text.get_width() // 2, HEIGHT // 2 + 5))

    # UI-ПАНЕЛЬ ВНИЗУ
    panel_y = HEIGHT - 240
    panel_height = 240

    panel_surface = pygame.Surface((WIDTH, panel_height))
    panel_surface.set_alpha(230)
    panel_surface.fill((10, 15, 25))
    screen.blit(panel_surface, (0, panel_y))

    pygame.draw.line(screen, GREEN, (0, panel_y), (WIDTH, panel_y), 3)

    # ИНДИКАТОР ТОПЛИВА
    fuel_x = WIDTH // 2 - 125
    fuel_y = panel_y + 10
    draw_fuel_gauge(screen, fuel_x, fuel_y, ship.fuel, MAX_FUEL)

    # ОСНОВНЫЕ ПОКАЗАТЕЛИ
    info_y = panel_y + 55

    alt_color = GREEN if altitude > 100 else (YELLOW if altitude > 50 else RED)
    alt_text = font_large.render(f"Высота: {max(0, int(altitude))} м", True, alt_color)
    screen.blit(alt_text, (20, info_y))

    fuel_mass = ship.fuel * FUEL_DENSITY
    mass_text = font_small.render(
        f"Масса: {int(current_mass)} кг (корабль: {int(DRY_MASS)} + топливо: {int(fuel_mass)})",
        True, (180, 180, 220)
    )
    screen.blit(mass_text, (20, info_y + 28))

    status_text = font_large.render(ship.landing_status, True, ship.status_color)
    screen.blit(status_text, (WIDTH - status_text.get_width() - 20, info_y))

    # ДАННЫЕ О СКОРОСТЯХ
    velocity_y = info_y + 65

    vx_color, vx_direction = get_velocity_info(speed_x, 'x')
    draw_arrow(screen, 35, velocity_y + 7, vx_direction, vx_color)
    vx_text = font_small.render(f"Скорость X: {speed_x:+.2f} м/с", True, vx_color)
    screen.blit(vx_text, (50, velocity_y))

    vy_color, vy_direction = get_velocity_info(speed_y, 'y')
    draw_arrow(screen, 35, velocity_y + 27, vy_direction, vy_color)
    vy_text = font_small.render(f"Скорость Y: {speed_y:+.2f} м/с", True, vy_color)
    screen.blit(vy_text, (50, velocity_y + 20))

    total_speed_color = GREEN if total_speed < 10 else (YELLOW if total_speed < 20 else RED)
    total_text = font_small.render(f"Общая: {total_speed:.2f} м/с", True, total_speed_color)
    screen.blit(total_text, (50, velocity_y + 40))

    # ДАННЫЕ ОБ УСКОРЕНИЯХ
    accel_x_start = 300

    ax_color, ax_direction = get_acceleration_info(accel_x, 'x')
    draw_arrow(screen, accel_x_start + 15, velocity_y + 7, ax_direction, ax_color, size=7)
    ax_text = font_small.render(f"Ускорение X: {accel_x:+.2f} м/с²", True, ax_color)
    screen.blit(ax_text, (accel_x_start + 30, velocity_y))

    ay_color, ay_direction = get_acceleration_info(accel_y, 'y')
    draw_arrow(screen, accel_x_start + 15, velocity_y + 27, ay_direction, ay_color, size=7)
    ay_text = font_small.render(f"Ускорение Y: {accel_y:+.2f} м/с²", True, ay_color)
    screen.blit(ay_text, (accel_x_start + 30, velocity_y + 20))

    total_accel_text = font_small.render(f"Общее: {total_accel:.2f} м/с²",
                                         True, (100, 180, 255))
    screen.blit(total_accel_text, (accel_x_start + 30, velocity_y + 40))

    # В функции update_ui, в блоке "ИНДИКАТОРЫ УГЛА И ТЯГИ":
    # Измените блок кода от строки, начинающейся с "angle_abs = abs(ship.angle)"
    # до строки, заканчивающейся комментарием "ВИЗУАЛИЗАЦИЯ УРОВНЕЙ ТЯГИ (10 уровней)"

    # ИНДИКАТОРЫ УГЛА И ТЯГИ
    controls_x = 640

    angle_abs = abs(ship.angle)
    circle_x = controls_x + 30
    circle_y = velocity_y + 30
    angle_color = draw_angle_indicator(screen, circle_x, circle_y, ship.angle, radius=25)

    # Добавляем значок поворота (стрелка) перед текстом угла
    icon_angle_x = controls_x
    icon_angle_y = velocity_y + 23
    draw_arrow(screen, icon_angle_x + 5, icon_angle_y + 7, 'none', angle_color, size=6)

    angle_text = font_small.render(f"Угол: {round(ship.angle, 1)}°", True, angle_color)
    screen.blit(angle_text, (circle_x + 35, velocity_y + 23))

    if not ship.landed and angle_abs >= 10 and altitude < 300:
        warn = font_small.render("! ВЫРАВНЯЙ!", True, RED)
        screen.blit(warn, (circle_x + 35, velocity_y + 40))

    # ТЯГА (выше круга угла)
    thrust_y = velocity_y - 25
    thrust_color = GREEN if ship.fuel > 0 else RED

    # Добавляем значок тяги (ракетный двигатель) перед текстом тяги
    icon_thrust_x = controls_x
    icon_thrust_y = thrust_y
    # Рисуем простой значок двигателя
    pygame.draw.polygon(screen, thrust_color, [
        (icon_thrust_x + 4, icon_thrust_y + 6),
        (icon_thrust_x + 8, icon_thrust_y),
        (icon_thrust_x + 12, icon_thrust_y + 6),
        (icon_thrust_x + 8, icon_thrust_y + 12)
    ])
    pygame.draw.polygon(screen, ORANGE, [
        (icon_thrust_x + 8, icon_thrust_y + 6),
        (icon_thrust_x + 6, icon_thrust_y + 12),
        (icon_thrust_x + 10, icon_thrust_y + 12)
    ])

    thrust_display = f"Тяга: {round(ship.thrust, 1)} кН (ур. {ship.thrust_level + 1}/10)"
    thrust_text = font_small.render(thrust_display, True, thrust_color)
    screen.blit(thrust_text, (controls_x + 20, thrust_y))

    # ВИЗУАЛИЗАЦИЯ УРОВНЕЙ ТЯГИ (10 уровней)
    level_y = velocity_y + 65
    level_width = 22
    level_spacing = 3

    for i in range(10):
        level_x = controls_x + i * (level_width + level_spacing)

        if i <= ship.thrust_level:
            if ship.fuel > 0:
                level_color = (0, 255 - i * 20, 0)
            else:
                level_color = (100, 0, 0)
        else:
            level_color = (50, 50, 50)

        pygame.draw.rect(screen, level_color, (level_x, level_y, level_width, 15))
        pygame.draw.rect(screen, (150, 150, 150), (level_x, level_y, level_width, 15), 1)

    # Направление (под шкалой тяги)
    direction_text = font_small.render(
        f"Направление: ({ship.direction_x:.2f}, {ship.direction_y:.2f})",
        True, (200, 150, 255)
    )
    screen.blit(direction_text, (controls_x, level_y + 20))

    # ПОДСКАЗКИ ПО УПРАВЛЕНИЮ
    hints_y = panel_y + panel_height - 25
    hint_font = pygame.font.Font(None, 18)

    hints = [
        "УПРАВЛЕНИЕ: M - переключить режим | ПРОБЕЛ - перезапуск",
    ]

    for hint in hints:
        hint_text = hint_font.render(hint, True, (150, 150, 150))
        screen.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, hints_y))