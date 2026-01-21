# ========================================
# ФИЗИКА КОРАБЛЯ
# ========================================
import math
import pygame
from constants import *

# Глобальные переменные для рельефа (устанавливаются из graphics.py)
landing_zones = []
get_ground_y = None


def set_terrain_functions(ground_func, zones):
    """
    Устанавливает функции работы с рельефом
    ground_func - функция получения высоты земли по X
    zones - список посадочных зон
    """
    global get_ground_y, landing_zones
    get_ground_y = ground_func
    landing_zones = zones


def normalize_angle(angle):
    """
    Приводит угол к диапазону -180° до +180°
    """
    angle = angle % 360
    if angle > 180:
        angle -= 360
    return angle


class Spaceship:
    """Космический корабль с векторной физикой и системой топлива"""

    def __init__(self, x, y):
        """Инициализация корабля"""
        # Позиция
        self.x = x
        self.y = y

        # Скорость (в пикселях/секунду)
        self.vx = 0.0
        self.vy = 0.0

        # Ускорение (в пикселях/секунду²)
        self.ax = 0.0
        self.ay = 0.0

        # Ориентация
        self.angle = 0.0
        self.direction_x = 0.0
        self.direction_y = -1.0

        # Тяга
        self.thrust = 0.0
        self.thrust_level = 0

        # Топливо
        self.fuel = MAX_FUEL
        self.fuel_warning = False

        # Статус посадки
        self.landed = False
        self.landing_status = "В ПОЛЁТЕ"
        self.status_color = GREEN
        self.landing_speed = 0.0

        # Время полёта
        self.start_time = pygame.time.get_ticks()
        self.flight_duration = 0

        # Режим управления
        self.control_mode = "manual"
        self.mode_change_notification = None
        self.mode_notification_timer = 0

        # Визуализация действий
        self.last_thrust_change = None
        self.last_angle_change = None
        self.action_display_timer = 0

        # Для предотвращения лагов
        self.last_thrust_up_time = 0
        self.last_thrust_down_time = 0

    def get_mass(self):
        """Вычисляем текущую массу корабля"""
        fuel_mass = self.fuel * FUEL_DENSITY
        return DRY_MASS + fuel_mass

    def update_direction_vector(self):
        """Вычисляем вектор направления ракеты из текущего угла"""
        angle_rad = math.radians(self.angle)
        self.direction_x = math.sin(angle_rad)
        self.direction_y = -math.cos(angle_rad)

    def get_altitude(self):
        """Вычисляем высоту над землёй в метрах"""
        if get_ground_y:
            ground_y = get_ground_y(self.x)
        else:
            ground_y = HEIGHT - 250

        distance_pixels = ground_y - (self.y + 70)
        altitude_meters = distance_pixels / PIXELS_PER_METER
        return max(0, altitude_meters)

    def consume_fuel(self, dt):
        """Расход топлива при работе двигателя"""
        if self.thrust > 0 and self.fuel > 0:
            fuel_used = self.thrust * FUEL_CONSUMPTION_RATE * dt
            self.fuel -= fuel_used

            if self.fuel < 0:
                self.fuel = 0
                self.thrust = 0

        if self.fuel < MAX_FUEL * 0.2:
            self.fuel_warning = True
        else:
            self.fuel_warning = False

    def find_nearest_landing_zone(self):
        """Находит ближайшую зону посадки"""
        if not landing_zones:
            return None, None

        min_distance = float('inf')
        nearest_zone = None

        for zone in landing_zones:
            zone_center_x = (zone['start_x'] + zone['end_x']) / 2
            distance = abs(self.x - zone_center_x)

            if distance < min_distance:
                min_distance = distance
                nearest_zone = zone

        if nearest_zone:
            center_x = (nearest_zone['start_x'] + nearest_zone['end_x']) / 2
            return center_x, nearest_zone

        return None, None

    def get_terrain_clearance_ahead(self):
        """
        Проверяет, есть ли достаточный клиренс впереди корабля
        Возвращает минимальную высоту над рельефом на пути следования
        """
        if not get_ground_y:
            return 999  # Большое значение если нет рельефа

        # Проверяем точки впереди по направлению движения
        look_ahead_distance = 150  # пикселей
        num_samples = 10

        min_clearance = float('inf')

        for i in range(num_samples):
            # Проверяем точки впереди
            check_x = self.x + (i / num_samples) * look_ahead_distance * (1 if self.vx > 0 else -1)

            # Ограничиваем координату экраном
            check_x = max(40, min(WIDTH - 40, check_x))

            ground_y = get_ground_y(check_x)
            clearance_pixels = ground_y - (self.y + 70)
            clearance_meters = clearance_pixels / PIXELS_PER_METER

            min_clearance = min(min_clearance, clearance_meters)

        return min_clearance

    def autopilot_control(self):
        """
        ПОЛНОСТЬЮ ПЕРЕПИСАННЫЙ АВТОПИЛОТ
        Использует PID-подобное управление с предиктивной логикой
        + защита от столкновения с рельефом
        + сглаживание угла для уменьшения дребезжания
        """
        altitude = self.get_altitude()
        speed_x = self.vx / PIXELS_PER_METER  # м/с
        speed_y = self.vy / PIXELS_PER_METER  # м/с (положительное = падение)

        self.last_thrust_change = None
        self.last_angle_change = None

        zone_center_x, zone = self.find_nearest_landing_zone()

        # Проверяем клиренс впереди
        terrain_clearance = self.get_terrain_clearance_ahead()

        # === ШАГ 1: ОПРЕДЕЛЯЕМ ЦЕЛЕВУЮ ПОЗИЦИЮ ===
        if zone_center_x is None:
            # Нет зоны - зависаем на месте
            target_x = self.x
        else:
            target_x = zone_center_x

        # === ШАГ 2: УПРАВЛЕНИЕ УГЛОМ (ГОРИЗОНТАЛЬНОЕ ДВИЖЕНИЕ) ===
        distance_to_target = target_x - self.x  # пиксели
        distance_meters = distance_to_target / PIXELS_PER_METER  # метры

        # Расчёт тормозного пути: s = v²/(2a)
        # При максимальном наклоне 25° получаем боковое ускорение ~4 м/с²
        max_lateral_accel = 4.0  # м/с²
        braking_distance_needed = (speed_x ** 2) / (2 * max_lateral_accel) if speed_x != 0 else 0

        # Определяем, в какой фазе находимся
        over_zone = False
        if zone is not None:
            over_zone = zone['start_x'] <= self.x <= zone['end_x']

        target_angle = 0

        # ПРОВЕРКА РЕЛЬЕФА - если слишком низко, выравниваемся!
        if terrain_clearance < 30 and abs(self.angle) > 5:
            # Опасно близко к земле - выравниваемся
            if abs(speed_x) > 0.5:
                target_angle = -speed_x * 8
                target_angle = max(-10, min(10, target_angle))
            else:
                target_angle = 0
        elif over_zone:
            # ФАЗА 3: НАД ЗОНОЙ - выравниваемся и убираем горизонталку
            if abs(speed_x) > 0.2:
                target_angle = -speed_x * 15  # Очень агрессивно гасим
                target_angle = max(-12, min(12, target_angle))
            else:
                target_angle = 0

        elif abs(distance_meters) > braking_distance_needed + 30:
            # ФАЗА 1: РАЗГОН К ЦЕЛИ
            # Целевая скорость зависит от расстояния
            desired_speed = distance_meters / 3  # Чем дальше, тем быстрее
            desired_speed = max(-15, min(15, desired_speed))  # Ограничиваем

            speed_error = desired_speed - speed_x
            target_angle = speed_error * 2.5  # P-регулятор
            target_angle = max(-25, min(25, target_angle))

        else:
            # ФАЗА 2: ТОРМОЖЕНИЕ
            # Нужно погасить скорость к моменту прибытия
            # Чем ближе к цели и чем выше скорость, тем сильнее тормозим

            # Если летим в направлении цели - тормозим
            if (speed_x > 0 and distance_meters > 0) or (speed_x < 0 and distance_meters < 0):
                # Летим к цели - нужно тормозить
                target_angle = -speed_x * 12  # Сильное торможение
                target_angle = max(-25, min(25, target_angle))
            else:
                # Летим от цели - разворачиваемся и летим обратно
                target_angle = distance_meters / 5
                target_angle = max(-25, min(25, target_angle))

        # СГЛАЖИВАНИЕ УГЛА - уменьшает дребезжание
        angle_error = target_angle - self.angle

        # Зона нечувствительности увеличена для уменьшения дребезжания
        dead_zone = 2.0  # Увеличено с 0.5 до 2.0

        if abs(angle_error) > dead_zone:
            # Плавное изменение - чем больше ошибка, тем быстрее корректируем
            if abs(angle_error) > 10:
                step = ANGLE_STEP * 1.5
            elif abs(angle_error) > 5:
                step = ANGLE_STEP * 1.0
            else:
                step = ANGLE_STEP * 0.6  # Медленнее возле цели

            if angle_error > 0:
                self.angle += step
                self.last_angle_change = "right"
            else:
                self.angle -= step
                self.last_angle_change = "left"

        # === ШАГ 3: УПРАВЛЕНИЕ ТЯГОЙ (ВЕРТИКАЛЬНОЕ ДВИЖЕНИЕ) ===

        # АДАПТИВНАЯ целевая скорость с учётом клиренса
        # Если низко над рельефом - замедляемся сильнее
        if terrain_clearance < 40:
            altitude_factor = 0.6  # Снижаемся медленнее
        elif altitude > 200:
            altitude_factor = 1.2  # Можем быстрее
        else:
            altitude_factor = 1.0

        if altitude > 200:
            target_speed_y = 20 * altitude_factor
        elif altitude > 150:
            target_speed_y = 15 * altitude_factor
        elif altitude > 100:
            target_speed_y = 12 * altitude_factor
        elif altitude > 60:
            target_speed_y = 8 * altitude_factor
        elif altitude > 30:
            target_speed_y = 5
        elif altitude > 15:
            target_speed_y = 3
        elif altitude > 8:
            target_speed_y = 2
        else:
            target_speed_y = 1.2  # Мягкая посадка

        # Компенсация угла - при наклоне нужно больше тяги
        angle_rad = math.radians(self.angle)
        vertical_efficiency = max(0.3, abs(math.cos(angle_rad)))  # Не даём упасть ниже 0.3

        # Расчёт необходимой тяги
        current_mass = self.get_mass()
        gravity_force_kn = (GRAVITY * current_mass) / 1000  # кН

        # PID-регулятор для скорости
        speed_error_y = speed_y - target_speed_y

        # P - пропорциональная составляющая
        thrust_correction = speed_error_y * 1.0

        # Базовая тяга = гравитация + коррекция, делённая на эффективность
        target_thrust_kn = (gravity_force_kn + thrust_correction) / vertical_efficiency

        # На малой высоте усиливаем реакцию
        if altitude < 20 and speed_y > target_speed_y + 1:
            target_thrust_kn += 4

        # Ограничиваем
        target_thrust_kn = max(0, min(30, target_thrust_kn))

        # Находим ближайший дискретный уровень
        best_level = 0
        min_diff = abs(THRUST_LEVELS[0] - target_thrust_kn)

        for i, level_thrust in enumerate(THRUST_LEVELS):
            diff = abs(level_thrust - target_thrust_kn)
            if diff < min_diff:
                min_diff = diff
                best_level = i

        # Применяем уровень тяги
        if best_level > self.thrust_level and self.fuel > 0:
            self.thrust_level += 1
            self.thrust = THRUST_LEVELS[self.thrust_level]
            self.last_thrust_change = "up"
        elif best_level < self.thrust_level:
            self.thrust_level -= 1
            self.thrust = THRUST_LEVELS[self.thrust_level]
            self.last_thrust_change = "down"

        if self.fuel <= 0:
            self.thrust = 0
            self.thrust_level = 0

        if self.last_thrust_change or self.last_angle_change:
            self.action_display_timer = 20

    def update(self, keys):
        """Обновление физики каждый кадр"""
        if self.landed:
            return

        if self.action_display_timer > 0:
            self.action_display_timer -= 1
            if self.action_display_timer == 0:
                self.last_thrust_change = None
                self.last_angle_change = None

        if self.mode_notification_timer > 0:
            self.mode_notification_timer -= 1
            if self.mode_notification_timer == 0:
                self.mode_change_notification = None

        # === РЕЖИМ УПРАВЛЕНИЯ ===
        if self.control_mode == "auto":
            self.autopilot_control()
        else:
            # Ручное управление
            self.last_thrust_change = None
            self.last_angle_change = None

            if keys[pygame.K_LEFT]:
                self.angle -= ANGLE_STEP
                self.last_angle_change = "left"
                self.action_display_timer = 20
            if keys[pygame.K_RIGHT]:
                self.angle += ANGLE_STEP
                self.last_angle_change = "right"
                self.action_display_timer = 20

            current_time = pygame.time.get_ticks()

            if keys[pygame.K_UP]:
                if current_time - self.last_thrust_up_time > 150:
                    if self.fuel > 0 and self.thrust_level < len(THRUST_LEVELS) - 1:
                        self.thrust_level += 1
                        self.thrust = THRUST_LEVELS[self.thrust_level]
                        self.last_thrust_change = "up"
                        self.action_display_timer = 20
                        self.last_thrust_up_time = current_time

            if keys[pygame.K_DOWN]:
                if current_time - self.last_thrust_down_time > 150:
                    if self.thrust_level > 0:
                        self.thrust_level -= 1
                        self.thrust = THRUST_LEVELS[self.thrust_level]
                        self.last_thrust_change = "down"
                        self.action_display_timer = 20
                        self.last_thrust_down_time = current_time

        if self.fuel <= 0:
            self.thrust = 0

        self.angle = normalize_angle(self.angle)
        self.update_direction_vector()
        self.consume_fuel(DT)

        # === ФИЗИКА ===
        current_mass = self.get_mass()
        thrust_force = self.thrust * 1000
        thrust_accel_meters = thrust_force / current_mass
        thrust_accel_pixels = thrust_accel_meters * PIXELS_PER_METER

        thrust_ax = thrust_accel_pixels * self.direction_x
        thrust_ay = thrust_accel_pixels * self.direction_y

        gravity_pixels = GRAVITY * PIXELS_PER_METER
        gravity_ax = 0.0
        gravity_ay = gravity_pixels

        self.ax = thrust_ax + gravity_ax
        self.ay = thrust_ay + gravity_ay

        self.vx += self.ax * DT
        self.vy += self.ay * DT

        self.x += self.vx * DT
        self.y += self.vy * DT

        # === СТОЛКНОВЕНИЕ ===
        if get_ground_y:
            ground_y = get_ground_y(self.x)
        else:
            ground_y = HEIGHT - 250

        if self.y + 70 >= ground_y:
            # Скорость при посадке в м/с
            speed_x_ms = abs(self.vx / PIXELS_PER_METER)
            speed_y_ms = abs(self.vy / PIXELS_PER_METER)
            self.landing_speed = math.sqrt(speed_x_ms ** 2 + speed_y_ms ** 2)

            self.landed = True
            self.y = ground_y - 70
            self.vy = 0
            self.vx = 0

            self.flight_duration = (pygame.time.get_ticks() - self.start_time) / 1000.0

            angle_abs = abs(self.angle)

            # Проверка зоны посадки
            in_zone = False
            if landing_zones:
                for zone in landing_zones:
                    if zone['start_x'] <= self.x <= zone['end_x']:
                        in_zone = True
                        break
            else:
                in_zone = True

            # Условия успешной посадки
            if not in_zone:
                self.landing_status = "КРУШЕНИЕ (ВНЕ ЗОНЫ)"
                self.status_color = RED
            elif self.landing_speed < 8 and angle_abs < 5:
                self.landing_status = "УСПЕХ"
                self.status_color = GREEN
            elif self.landing_speed < 12 and angle_abs < 12:
                self.landing_status = "ЖЁСТКАЯ ПОСАДКА"
                self.status_color = YELLOW
            else:
                self.landing_status = "КРУШЕНИЕ"
                self.status_color = RED

        # Границы экрана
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

    def toggle_mode(self):
        """Переключить режим управления"""
        if self.control_mode == "manual":
            self.control_mode = "auto"
            self.mode_change_notification = "АВТОПИЛОТ ВКЛЮЧЁН"
        else:
            self.control_mode = "manual"
            self.mode_change_notification = "РУЧНОЕ УПРАВЛЕНИЕ"

        self.mode_notification_timer = 90

    def reset(self):
        """Перезапуск"""
        if get_ground_y:
            ground_y = get_ground_y(WIDTH / 2)
        else:
            ground_y = HEIGHT - 250

        initial_y = ground_y - 70 - 600 * PIXELS_PER_METER
        self.__init__(WIDTH / 2, initial_y)