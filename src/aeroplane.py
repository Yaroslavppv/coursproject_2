from abc import ABC, abstractmethod


class BaseAeroplane(ABC):
    """
    Базовый класс для работы с самолетами
    """

    icao24: str
    callsign: str
    country: str
    on_ground: bool
    velocity: float
    geo_altitude: float

    @abstractmethod
    def __init__(self) -> None:
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @staticmethod
    @abstractmethod
    def cast_to_object_list(raw_data: dict):
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @abstractmethod
    def compare_altitude(self, other_plane: "BaseAeroplane"):
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @abstractmethod
    def compare_velocity(self, other_plane: "BaseAeroplane"):
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @staticmethod
    @abstractmethod
    def get_aeroplanes_by_altitude(planes: list, altitude_range: tuple):
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @staticmethod
    @abstractmethod
    def get_top_aeroplanes(planes: list, top_n: int, sort_by: str = "velocity") -> list:
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @abstractmethod
    def to_dict(self):
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass


class Aeroplane(BaseAeroplane):
    def __init__(
        self, icao24=None, callsign=None, country=None, on_ground=None, velocity=None, geo_altitude=None
    ) -> None:
        """
        Инициализация класса
        :param icao24: идентификацинный номер
        :param callsign: позывной
        :param country: страна
        :param on_ground: нахождение на земле
        :param velocity: скорость
        :param geo_altitude: высота
        """
        self.icao24 = str(icao24)
        self.callsign = str(callsign)
        self.country = str(country)
        self.on_ground = bool(on_ground)
        self.velocity = float(velocity) if velocity is not None else 0.0
        self.geo_altitude = float(geo_altitude) if geo_altitude is not None else 0.0
        self.processed_data = []

    @staticmethod
    def cast_to_object_list(raw_data: dict):
        """
        Преобразование в лист
        :param raw_data: словарь
        :return:
        """
        if not raw_data or "states" not in raw_data or raw_data["states"] is None:
            return []

        planes_list = []
        for el in raw_data["states"]:
            plane_obj = Aeroplane(
                icao24=el[0],
                callsign=el[1].strip() if el[1] else "N/A",
                country=el[2],
                on_ground=el[8],
                velocity=el[9],
                geo_altitude=el[13],
            )
            planes_list.append(plane_obj)

        return planes_list

    def compare_altitude(self, other_plane: "Aeroplane"):
        """
        Сравнивает высоту текущего самолета с другим
        :param other_plane: самолет для сравнения
        :return:
        """
        diff = round(abs((self.geo_altitude or 0) - (other_plane.geo_altitude or 0)), 2)

        if self.geo_altitude > other_plane.geo_altitude:
            return f"{self.callsign} летит выше {other_plane.callsign} на {diff} м."
        elif self.geo_altitude < other_plane.geo_altitude:
            return f"{self.callsign} летит ниже {other_plane.callsign} на {diff} м."
        else:
            return "Самолеты летят на одной высоте."

    def compare_velocity(self, other_plane: "Aeroplane"):
        """
        Сравнивает скорость текущего самолета с другим
        :param other_plane: самолет для сравнения
        :return:
        """
        diff = round(abs((self.velocity or 0) - (other_plane.velocity or 0)), 2)

        if self.velocity > other_plane.velocity:
            return f"{self.callsign} летит быстрее {other_plane.callsign} на {diff} м/с."
        elif self.velocity < other_plane.velocity:
            return f"{other_plane.callsign} летит быстрее {self.callsign} на {diff} м/с."
        else:
            return "Самолеты летят с одинаковой скоростью."

    @staticmethod
    def get_aeroplanes_by_altitude(planes: list, altitude_range: tuple) -> list:
        """
        Фильтрует список объектов Aeroplane по диапазону высот.
        :param planes: список самолетов
        :param altitude_range: кортеж (min_altitude, max_altitude)
        :return:
        """
        min_alt, max_alt = altitude_range
        return [plane for plane in planes if min_alt <= plane.geo_altitude <= max_alt]

    @staticmethod
    def get_top_aeroplanes(planes: list, top_n: int, sort_by: str = "velocity") -> list:
        """
        Сортирует самолеты по выбранному атрибуту (по умолчанию скорость)
        и возвращает первые top_n элементов.
        :param planes: список самолетов
        :param top_n: кол-во элементов
        :param sort_by: по чему идет сортировка
        :return:
        """
        sorted_list = sorted(planes, key=lambda p: getattr(p, sort_by, 0), reverse=True)
        return sorted_list[:top_n]

    def to_dict(self) -> dict:
        """
        Преобразует объект самолета в словарь для сохранения в JSON
        :return:
        """
        return {
            "icao24": self.icao24,
            "callsign": self.callsign,
            "country": self.country,
            "on_ground": self.on_ground,
            "velocity": self.velocity,
            "geo_altitude": self.geo_altitude,
        }
