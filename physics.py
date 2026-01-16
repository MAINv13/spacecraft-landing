# ========================================
# ФИЗИКА КОРАБЛЯ
# ========================================
import math
import pygame
from constants import *

# Глобальные переменные для взаимодействия с рельефом
landing_zones = []  # Список безопасных зон посадки
get_ground_y = None  # Функция получения высоты земли


def set_terrain_functions(ground_func, zones):
    """
    Устанавливает функции для работы с рельефом
    Вызывается из graphics.py при генерации местности
    """
    global get_ground_y, landing_zones
    get_ground_y = ground_func
    landing_zones = zones


class Spaceship:
    """Класс космического корабля с физической моделью"""

    def __init__(self, x, altitude):
        """
        Инициализация корабля
        x - горизонтальная позиция (пиксели)
        altitude - высота над землёй (метры)
        """
        # Позиция и скорость
        self.x = x
        self.vx = 0  # Горизонтальная скорость (м/с)
        self.vy = 0  # Вертикальная скорость (м/с, положительная = вниз)
        self.altitude = altitude  # Высота над землёй (метры)

        # Управление
        self.angle = 0  # Угол наклона (градусы, 0 = вертикально)
        self.thrust = 0  # Текущая тяга двигателей (кН)

        # Состояние посадки
        self.landed = False
        self.landing_status = "В ПОЛЁТЕ"
        self.status_color = GREEN
        self.landing_time = 0

        # ТАЙМЕР ПОЛЁТА
        self.start_time = pygame.time.get_ticks()  # Время старта в миллисекундах
        self.flight_duration = 0  # Длительность полёта (секунды)

        # Вычисляем начальную позицию Y на экране
        if get_ground_y:
            ground_y = get_ground_y(x)  # Получаем высоту земли в точке X
            self.y = ground_y - 70 - self.altitude * PIXELS_PER_METER
        else:
            self.y = HEIGHT - 190 - self.altitude * PIXELS_PER_METER

    def update(self, keys):
        """
        Обновление физики корабля каждый кадр
        keys - состояние клавиш (pygame.key.get_pressed())
        """
        if self.landed:
            return  # Если приземлились - не обновляем физику

        # ========================================
        # ОБРАБОТКА УПРАВЛЕНИЯ (✅ с плавным поворотом)
        # ========================================
        # Целевой угол (куда хотим повернуть)
        target_angle = self.angle

        if keys[pygame.K_LEFT]:
            target_angle = max(self.angle - ANGLE_STEP, -ANGLE_MAX)
        if keys[pygame.K_RIGHT]:
            target_angle = min(self.angle + ANGLE_STEP, ANGLE_MAX)

        # ✅ ПЛАВНАЯ интерполяция угла (убирает рывки при повороте)
        # Угол постепенно приближается к целевому (коэффициент 0.3 = 30% за кадр)
        self.angle = self.angle * 0.7 + target_angle * 0.3

        # Целевая тяга
        target_thrust = self.thrust

        if keys[pygame.K_UP]:
            target_thrust = min(self.thrust + THRUST_STEP, MAX_THRUST)
        if keys[pygame.K_DOWN]:
            target_thrust = max(self.thrust - THRUST_STEP, 0)

        # ✅ ПЛАВНОЕ изменение тяги (убирает рывки при изменении мощности)
        self.thrust = self.thrust * 0.8 + target_thrust * 0.2

        # ========================================
        # РАСЧЁТ СИЛ И УСКОРЕНИЙ
        # ========================================
        angle_rad = math.radians(self.angle)  # Переводим градусы в радианы

        # 1. Тяга двигателя
        thrust_force = self.thrust * 1000  # кН → Н (ньютоны)
        thrust_acceleration = thrust_force / SHIP_MASS  # F = ma → a = F/m
        # Разложение ускорения по осям (sin для X, cos для Y)
        thrust_ax = thrust_acceleration * math.sin(angle_rad)
        thrust_ay = -thrust_acceleration * math.cos(angle_rad)  # Минус, т.к. Y вниз

        # 2. ✅ БЕЗ демпфирования - чистая физика
        drag_ax = 0
        drag_ay = 0

        # 3. Общее ускорение = гравитация + тяга
        ax = thrust_ax + drag_ax
        ay = GRAVITY + thrust_ay + drag_ay

        # ========================================
        # ОБНОВЛЕНИЕ СКОРОСТИ И ПОЗИЦИИ
        # ========================================
        # Метод Эйлера: v_new = v_old + a * dt
        self.vx += ax * DT
        self.vy += ay * DT

        # ✅ Прямое обновление позиции БЕЗ сглаживания
        self.altitude -= self.vy * DT  # Высота уменьшается при падении
        self.x += self.vx * DT * PIXELS_PER_METER  # Горизонтальное движение

        # Получаем высоту земли в текущей позиции
        if get_ground_y:
            ground_y = get_ground_y(self.x)
        else:
            ground_y = HEIGHT - 120

        # Пересчитываем экранную координату Y
        self.y = ground_y - 70 - self.altitude * PIXELS_PER_METER

        # ========================================
        # ПРОВЕРКА СТОЛКНОВЕНИЯ С ЗЕМЛЁЙ
        # ========================================
        if self.y >= ground_y - 70:
            self.altitude = 0
            self.landed = True
            self.y = ground_y - 70
            self.landing_time = pygame.time.get_ticks()

            # Вычисляем длительность полёта
            self.flight_duration = (self.landing_time - self.start_time) / 1000.0

            # Параметры посадки
            landing_speed = abs(self.vy)  # Скорость удара
            angle_abs = abs(self.angle)  # Угол наклона

            # Проверка: в зоне посадки или нет?
            in_landing_zone = False
            if landing_zones:
                for zone in landing_zones:
                    if zone['start_x'] <= self.x <= zone['end_x']:
                        in_landing_zone = True
                        break
            else:
                in_landing_zone = True

            # Определение результата посадки
            if not in_landing_zone:
                self.landing_status = "КРУШЕНИЕ (ВНЕ ЗОНЫ)"
                self.status_color = RED
            elif landing_speed < 10 and angle_abs < 5:
                self.landing_status = "УСПЕХ"
                self.status_color = GREEN
            elif landing_speed < 15 and angle_abs < 15:
                self.landing_status = "ЖЁСТКАЯ ПОСАДКА"
                self.status_color = YELLOW
            else:
                self.landing_status = "КРУШЕНИЕ"
                self.status_color = RED

        # ========================================
        # ОГРАНИЧЕНИЕ ПО КРАЯМ ЭКРАНА
        # ========================================
        if self.x < 40:
            self.x = 40
            self.vx = 0  # Останавливаем
        if self.x > WIDTH - 40:
            self.x = WIDTH - 40
            self.vx = 0

    def get_flight_time(self):
        """Получить текущее время полёта в секундах"""
        if self.landed:
            return self.flight_duration  # Если приземлились - возвращаем зафиксированное время
        else:
            return (pygame.time.get_ticks() - self.start_time) / 1000.0  # Текущее время

    def reset(self):
        """Сброс корабля в начальное состояние"""
        self.__init__(WIDTH / 2, 600)
