# ========================================
# ФИЗИКА КОРАБЛЯ (РАБОТА С self.y)
# ========================================
import math
import pygame
from constants import *

landing_zones = []
get_ground_y = None


def set_terrain_functions(ground_func, zones):
    global get_ground_y, landing_zones
    get_ground_y = ground_func
    landing_zones = zones


def normalize_angle(angle):
    """
    Приводит угол к диапазону -180° до +180°

    Примеры:
    370° → 10°
    -370° → -10°
    540° → 180°
    720° → 0°
    """
    # Приводим к диапазону 0-360
    angle = angle % 360

    # Если угол больше 180, переводим в отрицательный диапазон
    if angle > 180:
        angle -= 360

    return angle


class Spaceship:
    """Космический корабль с векторной физикой"""

    def __init__(self, x, y):
        """Инициализация корабля"""
        self.x = x
        self.y = y

        self.vx = 0.0
        self.vy = 0.0

        self.ax = 0.0
        self.ay = 0.0

        self.angle = 0.0
        self.direction_x = 0.0
        self.direction_y = -1.0

        self.thrust = 0.0

        self.landed = False
        self.landing_status = "В ПОЛЁТЕ"
        self.status_color = GREEN
        self.landing_speed = 0.0

        self.start_time = pygame.time.get_ticks()
        self.flight_duration = 0

    def update_direction_vector(self):
        """Вычисляем вектор направления ракеты из текущего угла"""
        angle_rad = math.radians(self.angle)
        self.direction_x = math.sin(angle_rad)
        self.direction_y = -math.cos(angle_rad)

    def get_altitude(self):
        """Вычисляем высоту над землёй в метрах (для UI)"""
        if get_ground_y:
            ground_y = get_ground_y(self.x)
        else:
            ground_y = HEIGHT - 180

        distance_pixels = ground_y - (self.y + 70)
        altitude_meters = distance_pixels / PIXELS_PER_METER
        return max(0, altitude_meters)

    def update(self, keys):
        """Обновление физики каждый кадр"""
        if self.landed:
            return

        # ШАГ 1: УПРАВЛЕНИЕ УГЛОМ
        if keys[pygame.K_LEFT]:
            self.angle -= ANGLE_STEP
        if keys[pygame.K_RIGHT]:
            self.angle += ANGLE_STEP

        # ✅ НОВОЕ: Нормализуем угол к диапазону -180° до +180°
        self.angle = normalize_angle(self.angle)

        self.update_direction_vector()

        # ШАГ 2: УПРАВЛЕНИЕ ТЯГОЙ
        if keys[pygame.K_UP]:
            self.thrust += THRUST_STEP
            if self.thrust > MAX_THRUST:
                self.thrust = MAX_THRUST

        if keys[pygame.K_DOWN]:
            self.thrust -= THRUST_STEP
            if self.thrust < 0:
                self.thrust = 0

        # ШАГ 3: ВЫЧИСЛЯЕМ УСКОРЕНИЕ
        thrust_force = self.thrust * 1000
        thrust_accel_meters = thrust_force / SHIP_MASS
        thrust_accel_pixels = thrust_accel_meters * PIXELS_PER_METER

        thrust_ax = thrust_accel_pixels * self.direction_x
        thrust_ay = thrust_accel_pixels * self.direction_y

        gravity_pixels = GRAVITY * PIXELS_PER_METER
        gravity_ax = 0.0
        gravity_ay = gravity_pixels

        self.ax = thrust_ax + gravity_ax
        self.ay = thrust_ay + gravity_ay

        # ШАГ 4: ОБНОВЛЯЕМ СКОРОСТЬ
        self.vx += self.ax * DT
        self.vy += self.ay * DT

        # ШАГ 5: ОБНОВЛЯЕМ ПОЗИЦИЮ
        self.x += self.vx * DT
        self.y += self.vy * DT

        # ШАГ 6: ПРОВЕРКА СТОЛКНОВЕНИЯ С ЗЕМЛЁЙ
        if get_ground_y:
            ground_y = get_ground_y(self.x)
        else:
            ground_y = HEIGHT - 180

        if self.y + 70 >= ground_y:
            landing_speed_pixels = abs(self.vy)
            self.landing_speed = landing_speed_pixels / PIXELS_PER_METER

            self.landed = True
            self.y = ground_y - 70
            self.vy = 0
            self.vx = 0
            self.flight_duration = (pygame.time.get_ticks() - self.start_time) / 1000.0

            angle_abs = abs(self.angle)

            # Проверка зоны
            in_zone = False
            if landing_zones:
                for zone in landing_zones:
                    if zone['start_x'] <= self.x <= zone['end_x']:
                        in_zone = True
                        break
            else:
                in_zone = True

            # Определяем результат
            if not in_zone:
                self.landing_status = "КРУШЕНИЕ (ВНЕ ЗОНЫ)"
                self.status_color = RED
            elif self.landing_speed < 10 and angle_abs < 5:
                self.landing_status = "УСПЕХ"
                self.status_color = GREEN
            elif self.landing_speed < 15 and angle_abs < 15:
                self.landing_status = "ЖЁСТКАЯ ПОСАДКА"
                self.status_color = YELLOW
            else:
                self.landing_status = "КРУШЕНИЕ"
                self.status_color = RED

        # ГРАНИЦЫ ЭКРАНА
        if self.x < 40:
            self.x = 40
            self.vx = 0
        if self.x > WIDTH - 40:
            self.x = WIDTH - 40
            self.vx = 0

    def get_flight_time(self):
        """Получить время полёта"""
        if self.landed:
            return self.flight_duration
        return (pygame.time.get_ticks() - self.start_time) / 1000.0

    def reset(self):
        """Перезапуск"""
        if get_ground_y:
            ground_y = get_ground_y(WIDTH / 2)
        else:
            ground_y = HEIGHT - 180

        initial_y = ground_y - 70 - 600 * PIXELS_PER_METER
        self.__init__(WIDTH / 2, initial_y)
