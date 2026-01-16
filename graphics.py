# ========================================
# ГРАФИКА И ВИЗУАЛИЗАЦИЯ
# ========================================
import pygame
import math
import random
import time
from constants import *

# Глобальные переменные для рельефа
terrain_points = []  # Точки линии рельефа [(x1, y1), (x2, y2), ...]
landing_zones = []  # Зоны посадки [{start_x, end_x, y}, ...]


def generate_terrain():
    """
    Генерирует холмистую местность с посадочными площадками
    Вызывается при старте игры и при нажатии ПРОБЕЛ
    """
    global terrain_points, landing_zones

    import physics  # Импортируем для передачи функций рельефа

    terrain_points = []
    landing_zones = []

    base_y = HEIGHT - 120  # Базовая линия земли

    # Параметры генерации
    num_landing_zones = 3  # Количество посадочных площадок
    zone_width = 130  # Ширина каждой площадки (пиксели)
    total_zones_width = num_landing_zones * zone_width
    available_width = WIDTH - total_zones_width
    segment_width = available_width // (num_landing_zones + 1)

    current_x = 0

    # Генерация: [холмы] - [площадка] - [холмы] - [площадка] - ...
    for i in range(num_landing_zones + 1):
        if i > 0:
            # Добавляем плоскую посадочную площадку
            zone_start_x = current_x
            zone_end_x = current_x + zone_width

            terrain_points.append((zone_start_x, base_y))
            terrain_points.append((zone_end_x, base_y))

            landing_zones.append({
                'start_x': zone_start_x,
                'end_x': zone_end_x,
                'y': base_y
            })

            current_x = zone_end_x

        # Добавляем холмистый участок
        if i < num_landing_zones:
            segment_start = current_x
            segment_end = current_x + segment_width

            num_hills = random.randint(4, 7)  # Количество холмов на участке
            hill_width = segment_width / num_hills

            for h in range(num_hills):
                hill_x = segment_start + h * hill_width
                hill_height = random.randint(-40, 70)  # Случайная высота
                terrain_points.append((int(hill_x), base_y - hill_height))

            current_x = segment_end

    # Добавляем крайние точки
    terrain_points.insert(0, (0, terrain_points[0][1]))
    terrain_points.append((WIDTH, terrain_points[-1][1]))
    terrain_points.sort(key=lambda p: p[0])  # Сортируем по X

    # Передаём функции рельефа в physics.py
    physics.set_terrain_functions(get_ground_y, landing_zones)


def get_ground_y(x):
    """
    Получить высоту земли в точке X (линейная интерполяция)
    Используется для проверки столкновения корабля с рельефом
    """
    if not terrain_points:
        return HEIGHT - 120

    # Ищем два соседних точки рельефа
    for i in range(len(terrain_points) - 1):
        x1, y1 = terrain_points[i]
        x2, y2 = terrain_points[i + 1]

        if x1 <= x <= x2:
            if x2 - x1 == 0:
                return y1
            # Линейная интерполяция: y = y1 + (y2 - y1) * t
            t = (x - x1) / (x2 - x1)
            return y1 + t * (y2 - y1)

    return terrain_points[-1][1]


def draw_stars(screen):
    """Рисование звёзд на фоне (псевдослучайные позиции)"""
    for i in range(100):
        x = (i * 137) % WIDTH
        y = (i * 73) % (HEIGHT // 3)
        pygame.draw.circle(screen, WHITE, (x, y), 1)


def draw_surface(screen):
    """Рисование рельефной поверхности планеты"""
    if not terrain_points:
        generate_terrain()

    # Рисуем зелёную линию рельефа
    pygame.draw.lines(screen, GREEN, False, terrain_points, 5)

    # Заполняем землю под рельефом серым цветом
    ground_polygon = list(terrain_points) + [(WIDTH, HEIGHT), (0, HEIGHT)]
    pygame.draw.polygon(screen, (50, 50, 50), ground_polygon)

    # ========================================
    # ВЫДЕЛЯЕМ ПОСАДОЧНЫЕ ЗОНЫ (зелёные площадки)
    # ========================================
    for zone in landing_zones:
        zone_width = zone['end_x'] - zone['start_x']
        zone_height = 40

        # Полупрозрачная зелёная заливка
        landing_surface = pygame.Surface((zone_width, zone_height), pygame.SRCALPHA)
        landing_surface.fill((0, 255, 0, 120))
        screen.blit(landing_surface, (zone['start_x'], zone['y'] - zone_height))

        # Яркая толстая верхняя линия
        pygame.draw.line(screen, (0, 255, 0),
                         (zone['start_x'], zone['y']),
                         (zone['end_x'], zone['y']), 10)

        # Мигающие индикаторы по краям (2 раза в секунду)
        if int(time.time() * 2) % 2 == 0:
            pygame.draw.circle(screen, (150, 255, 150), (zone['start_x'] + 5, zone['y']), 10)
            pygame.draw.circle(screen, (150, 255, 150), (zone['end_x'] - 5, zone['y']), 10)

        # Надпись "ПЛОЩАДКА"
        font = pygame.font.Font(None, 22)
        text = font.render("ПЛОЩАДКА", True, (255, 255, 255))
        text_shadow = font.render("ПЛОЩАДКА", True, (0, 100, 0))
        text_x = zone['start_x'] + zone_width // 2 - text.get_width() // 2
        text_y = zone['y'] - 20
        screen.blit(text_shadow, (text_x + 1, text_y + 1))  # Тень
        screen.blit(text, (text_x, text_y))


def draw_altitude_grid(screen, font):
    """Рисование сетки высот (горизонтальные линии)"""
    for alt in range(0, 1001, 200):  # Каждые 200 метров
        y = HEIGHT - 120 - alt * PIXELS_PER_METER
        if 0 < y < HEIGHT - 120:
            pygame.draw.line(screen, (0, 100, 0), (0, int(y)), (WIDTH, int(y)), 1)
            text = font.render(f"{alt}м", True, (0, 150, 0))
            screen.blit(text, (10, int(y) - 10))


# ========================================
# ВЗРЫВ (программная анимация без картинок)
# ========================================
explosion_particles = []  # Частицы взрыва
smoke_clouds = []  # Облака дыма
explosion_initialized = False


def draw_explosion_advanced(screen, x, y, frame):
    """
    Красивый программный взрыв с дымом
    frame - текущий кадр анимации (0-120)
    """
    global explosion_particles, smoke_clouds, explosion_initialized

    if frame > 120:  # Анимация 2 секунды (120 кадров при 60 FPS)
        return

    # Инициализация частиц при первом кадре
    if frame == 0 or not explosion_initialized:
        explosion_particles = []
        smoke_clouds = []
        explosion_initialized = True

        # Генерируем 80 частиц разных типов
        for i in range(80):
            particle_type = random.choice(['fire', 'fire', 'smoke', 'spark', 'debris'])
            explosion_particles.append({
                'angle': random.uniform(0, 2 * math.pi),  # Направление
                'speed': random.uniform(1.5, 7),  # Скорость разлёта
                'size': random.randint(3, 15),  # Размер
                'type': particle_type,
                'lifetime': random.randint(60, 120),  # Время жизни
                'rotation': random.uniform(0, 360)  # Вращение для обломков
            })

        # Генерируем 15 клубов дыма
        for i in range(15):
            smoke_clouds.append({
                'offset_x': random.uniform(-60, 60),
                'offset_y': random.uniform(-30, 30),
                'start_frame': random.randint(40, 70),  # Когда появится
                'speed_y': random.uniform(-0.5, -1.5),  # Поднимается вверх
                'speed_x': random.uniform(-0.3, 0.3),  # Немного в стороны
                'size_multiplier': random.uniform(0.8, 1.5),
                'darkness': random.randint(40, 70)
            })

    center_x = int(x)
    center_y = int(y)

    # === 1. ЦЕНТРАЛЬНАЯ ВСПЫШКА (белая) ===
    if frame < 20:
        flash_size = int(150 - frame * 6)
        if flash_size > 0:
            flash_surf = pygame.Surface((flash_size * 2, flash_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(flash_surf, (255, 255, 255, 220), (flash_size, flash_size), flash_size)
            screen.blit(flash_surf, (center_x - flash_size, center_y - flash_size))
            pygame.draw.circle(flash_surf, (255, 255, 150, 255), (flash_size, flash_size), int(flash_size * 0.6))
            screen.blit(flash_surf, (center_x - flash_size, center_y - flash_size))

    # === 2. ОГНЕННЫЙ ШАР (оранжево-красный) ===
    if frame < 70:
        fireball_size = int(50 + frame * 2)
        layers = [
            (fireball_size, (200, 50, 0, 200)),
            (int(fireball_size * 0.75), (255, 100, 0, 220)),
            (int(fireball_size * 0.5), (255, 180, 0, 240)),
            (int(fireball_size * 0.3), (255, 220, 100, 250))
        ]
        for size, color in layers:
            fire_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(fire_surf, color, (size, size), size)
            screen.blit(fire_surf, (center_x - size, center_y - size))

    # === 3. УДАРНАЯ ВОЛНА (расширяющиеся кольца) ===
    if frame < 40:
        for i in range(4):
            ring_radius = int((frame + i * 8) * 4)
            if ring_radius < 200:
                alpha = max(0, 200 - frame * 4 - i * 40)
                ring_surf = pygame.Surface((ring_radius * 2, ring_radius * 2), pygame.SRCALPHA)
                ring_color = (255, 150, 0, alpha)
                pygame.draw.circle(ring_surf, ring_color, (ring_radius, ring_radius), ring_radius, 4)
                screen.blit(ring_surf, (center_x - ring_radius, center_y - ring_radius))

    # === 4. ЧАСТИЦЫ (огонь, искры, обломки) ===
    for particle in explosion_particles:
        if frame > particle['lifetime']:
            continue

        # Позиция частицы (летит от центра)
        dist = particle['speed'] * frame * 1.5
        px = center_x + int(dist * math.cos(particle['angle']))
        py = center_y + int(dist * math.sin(particle['angle']))
        size = max(1, particle['size'] - frame // 10)

        if particle['type'] == 'fire':
            # Огненные частицы (меняют цвет со временем)
            if frame < 35:
                color = (255, random.randint(150, 200), 0, 255)
            elif frame < 70:
                color = (255, random.randint(50, 100), 0, 200)
            else:
                fade = max(0, 255 - (frame - 70) * 5)
                color = (200, 0, 0, fade)
            part_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(part_surf, color, (size, size), size)
            screen.blit(part_surf, (px - size, py - size))

        elif particle['type'] == 'smoke':
            # Дымные частицы (появляются позже)
            if frame > 35:
                alpha = min(200, (frame - 35) * 5)
                smoke_size = size + (frame - 35) // 4
                color = (60, 60, 70, alpha)
                smoke_surf = pygame.Surface((smoke_size * 2, smoke_size * 2), pygame.SRCALPHA)
                pygame.draw.circle(smoke_surf, color, (smoke_size, smoke_size), smoke_size)
                screen.blit(smoke_surf, (px - smoke_size, py - smoke_size))

        elif particle['type'] == 'spark':
            # Яркие искры (линии)
            if frame < 50:
                length = size * 3
                end_x = px + int(length * math.cos(particle['angle']))
                end_y = py + int(length * math.sin(particle['angle']))
                if frame < 25:
                    color = (255, 255, 200)
                else:
                    fade = max(0, 255 - (frame - 25) * 10)
                    color = (255, fade, 0)
                pygame.draw.line(screen, color, (px, py), (end_x, end_y), 2)

        elif particle['type'] == 'debris':
            # Обломки (вращающиеся квадраты)
            if frame < 90:
                debris_color = (random.randint(50, 80), random.randint(40, 60), random.randint(30, 50))
                debris_size = max(2, size - frame // 15)
                debris_surf = pygame.Surface((debris_size * 3, debris_size * 3), pygame.SRCALPHA)
                debris_rect = pygame.Rect(0, 0, debris_size * 2, debris_size * 2)
                debris_rect.center = (debris_size * 1.5, debris_size * 1.5)
                pygame.draw.rect(debris_surf, debris_color, debris_rect)
                rotated = pygame.transform.rotate(debris_surf, particle['rotation'] + frame * 10)
                rect = rotated.get_rect(center=(px, py))
                screen.blit(rotated, rect)

    # === 5. БОЛЬШИЕ КЛУБЫ ДЫМА (поднимаются вверх) ===
    for cloud in smoke_clouds:
        if frame < cloud['start_frame']:
            continue
        time_alive = frame - cloud['start_frame']

        # Позиция (движется вверх и в стороны)
        cloud_x = center_x + cloud['offset_x'] + int(cloud['speed_x'] * time_alive)
        cloud_y = center_y + cloud['offset_y'] + int(cloud['speed_y'] * time_alive)

        # Размер растёт
        base_radius = int(30 * cloud['size_multiplier'])
        cloud_radius = base_radius + int(time_alive * 2.5)
        if cloud_radius > 180:
            cloud_radius = 180

        # Прозрачность: появляется → держится → исчезает
        if time_alive < 15:
            alpha = min(150, time_alive * 10)
        elif time_alive < 70:
            alpha = 150
        else:
            alpha = max(0, 150 - (time_alive - 70) * 3)

        if alpha > 0 and cloud_radius > 0:
            cloud_surf = pygame.Surface((cloud_radius * 2, cloud_radius * 2), pygame.SRCALPHA)

            # Облако из 5 кругов для объёма
            smoke_positions = [(0, 0, 1.0), (-15, -10, 0.8), (15, -8, 0.75), (-10, 12, 0.7), (12, 10, 0.65)]
            for offset_x, offset_y, size_mult in smoke_positions:
                circle_radius = int(cloud_radius * size_mult)
                circle_center_x = cloud_radius + offset_x
                circle_center_y = cloud_radius + offset_y
                darkness = cloud['darkness']
                smoke_color = (darkness, darkness, darkness + 10, max(0, int(alpha * size_mult)))
                if circle_center_x > 0 and circle_center_y > 0 and circle_radius > 0:
                    pygame.draw.circle(cloud_surf, smoke_color, (circle_center_x, circle_center_y), circle_radius)
            screen.blit(cloud_surf, (cloud_x - cloud_radius, cloud_y - cloud_radius))

    # === 6. ЦЕНТРАЛЬНОЕ ОБЛАКО ДЫМА ===
    if frame > 50:
        main_smoke_radius = int((frame - 50) * 2.5)
        if main_smoke_radius > 0 and main_smoke_radius < 150:
            alpha = min(180, (frame - 50) * 3)
            main_smoke_surf = pygame.Surface((main_smoke_radius * 2, main_smoke_radius * 2), pygame.SRCALPHA)
            for i, (offset_x, offset_y) in enumerate([(-20, 15), (0, 0), (15, -10), (-10, -8)]):
                smoke_color = (50 + i * 3, 50 + i * 3, 55 + i * 3, max(0, alpha - i * 20))
                pygame.draw.circle(main_smoke_surf, smoke_color,
                                   (main_smoke_radius + offset_x, main_smoke_radius + offset_y),
                                   int(main_smoke_radius * 0.85))
            screen.blit(main_smoke_surf, (center_x - main_smoke_radius, center_y - main_smoke_radius))


def draw_ship(screen, ship):
    """Рисование космического корабля"""
    temp_surface = pygame.Surface((100, 140), pygame.SRCALPHA)

    # Нос корабля (оранжевый треугольник)
    pygame.draw.polygon(temp_surface, (255, 140, 0), [(50, 0), (38, 24), (62, 24)])

    # Корпус (детальная отрисовка)
    pygame.draw.rect(temp_surface, (200, 120, 50), (38, 24, 24, 4))
    pygame.draw.rect(temp_surface, (255, 150, 60), (36, 28, 28, 20))
    pygame.draw.rect(temp_surface, (190, 190, 190), (40, 32, 20, 14))

    # Иллюминаторы
    for px in [43, 48, 53, 57]:
        for py in [35, 40]:
            pygame.draw.circle(temp_surface, (130, 130, 130), (px, py), 1)

    # Детали корпуса
    pygame.draw.rect(temp_surface, (240, 220, 180), (34, 48, 32, 30))
    pygame.draw.rect(temp_surface, (160, 110, 60), (40, 56, 20, 18))
    pygame.draw.ellipse(temp_surface, (120, 220, 180), (42, 58, 16, 14))
    pygame.draw.ellipse(temp_surface, (220, 255, 220), (43, 59, 6, 6))
    pygame.draw.rect(temp_surface, (190, 110, 50), (32, 78, 36, 8))
    pygame.draw.rect(temp_surface, (240, 200, 150), (30, 86, 40, 20))

    # Опоры/шасси
    pygame.draw.rect(temp_surface, (200, 150, 100), (14, 82, 18, 26))
    pygame.draw.rect(temp_surface, (200, 150, 100), (68, 82, 18, 26))
    pygame.draw.rect(temp_surface, (200, 150, 100), (42, 102, 16, 10))

    # Стабилизаторы (боковые крылья)
    pygame.draw.polygon(temp_surface, (210, 110, 40), [(16, 88), (30, 88), (28, 112), (14, 112)])
    pygame.draw.polygon(temp_surface, (120, 60, 30), [(15, 110), (28, 109), (27, 130), (14, 130)])
    pygame.draw.polygon(temp_surface, (210, 110, 40), [(84, 88), (70, 88), (72, 112), (86, 112)])
    pygame.draw.polygon(temp_surface, (120, 60, 30), [(85, 110), (72, 109), (73, 130), (86, 130)])

    # Нижние стабилизаторы
    pygame.draw.polygon(temp_surface, (210, 110, 40), [(44, 108), (56, 108), (54, 132), (46, 132)])
    pygame.draw.polygon(temp_surface, (120, 60, 30), [(46, 130), (54, 130), (52, 140), (48, 140)])

    # Поворот корабля на угол
    rotated = pygame.transform.rotate(temp_surface, -ship.angle)
    rect = rotated.get_rect(center=(int(ship.x), int(ship.y)))
    screen.blit(rotated, rect)


def draw_thrust(screen, ship):
    """Рисование пламени двигателей"""
    if ship.thrust == 0:
        return  # Нет тяги - нет пламени

    angle_rad = math.radians(ship.angle)
    flame_base_length = (ship.thrust / MAX_THRUST) * 70 + 30  # Длина пламени

    # Три двигателя (левый, правый, центральный)
    engines = [(-30, 60), (30, 60), (0, 70)]

    for engine_idx, (engine_offset_x, engine_offset_y) in enumerate(engines):
        # Поворот позиции двигателя вместе с кораблём
        rotated_offset_x = engine_offset_x * math.cos(angle_rad) - engine_offset_y * math.sin(angle_rad)
        rotated_offset_y = engine_offset_x * math.sin(angle_rad) + engine_offset_y * math.cos(angle_rad)

        start_x = ship.x + rotated_offset_x
        start_y = ship.y + rotated_offset_y

        # Варьируем длину для каждого двигателя
        if engine_idx == 1:
            flame_length = flame_base_length * 0.95
        elif engine_idx == 2:
            flame_length = flame_base_length * 1.05
        else:
            flame_length = flame_base_length

        # Направление пламени (противоположно направлению корабля)
        flame_dir_x = -math.sin(angle_rad)
        flame_dir_y = math.cos(angle_rad)

        end_x = start_x + flame_length * flame_dir_x
        end_y = start_y + flame_length * flame_dir_y

        # Ширина пламени
        flame_width = (ship.thrust / MAX_THRUST) * 10 + 5
        perp_x = flame_dir_y * flame_width / 2
        perp_y = -flame_dir_x * flame_width / 2

        intensity = int(160 + (ship.thrust / MAX_THRUST) * 90)

        # Внешний слой (оранжевый)
        points = [(int(start_x - perp_x), int(start_y - perp_y)),
                  (int(start_x + perp_x), int(start_y + perp_y)),
                  (int(end_x), int(end_y))]
        pygame.draw.polygon(screen, (255, intensity, 20), points)

        # Средний слой (жёлтый)
        inner_length = flame_length * 0.65
        inner_end_x = start_x + inner_length * flame_dir_x
        inner_end_y = start_y + inner_length * flame_dir_y
        inner_points = [(int(start_x - perp_x * 0.5), int(start_y - perp_y * 0.5)),
                        (int(start_x + perp_x * 0.5), int(start_y + perp_y * 0.5)),
                        (int(inner_end_x), int(inner_end_y))]
        pygame.draw.polygon(screen, (255, 255, 150), inner_points)

        # Внутренний слой (белый)
        white_length = flame_length * 0.3
        white_end_x = start_x + white_length * flame_dir_x
        white_end_y = start_y + white_length * flame_dir_y
        white_points = [(int(start_x - perp_x * 0.2), int(start_y - perp_y * 0.2)),
                        (int(start_x + perp_x * 0.2), int(start_y + perp_y * 0.2)),
                        (int(white_end_x), int(white_end_y))]
        pygame.draw.polygon(screen, (255, 255, 255), white_points)


def draw_frame(screen, ship, font_small, explosion_frame=-1):
    """Рисование полного кадра"""
    screen.fill((0, 8, 20))  # Тёмно-синий фон (космос)
    draw_stars(screen)
    draw_surface(screen)
    draw_altitude_grid(screen, font_small)

    if explosion_frame >= 0:
        draw_explosion_advanced(screen, ship.x, ship.y, explosion_frame)
    else:
        draw_thrust(screen, ship)
        draw_ship(screen, ship)
