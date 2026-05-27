import json
import os
from abc import ABC, abstractmethod


class BaseFileManager(ABC):
    """
    Базовый абстрактный медод для работы с файлами
    """

    @abstractmethod
    def __init__(self) -> None:
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass


class FileManager(BaseFileManager):
    def __init__(self, filename: str):
        """
        Инициализация класса
        :param filename: имя файла, куда сохранять
        """
        self.directory = "data"
        self.filename = os.path.join(self.directory, filename)
        if not os.path.exists(self.filename):
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump([], f)
            print(f"Файл {self.filename} был успешно создан.")

    def add_plane(self, planes):
        """
        Добавляет один самолет или целый список в JSON-файл
        :param planes: список самолетов
        :return:
        """
        if not isinstance(planes, list):
            planes = [planes]

        data = []

        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, list):
                        data = []
            except (json.JSONDecodeError, FileNotFoundError):
                data = []

        for plane in planes:
            data.append(plane.to_dict())

        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def get_planes_by_criteria(self, criteria: dict) -> list:
        """
        Ищет самолеты в файле по заданным критериям.
        :param criteria: критерий поиска
        :return:
        """
        if not os.path.exists(self.filename):
            return []

        with open(self.filename, "r", encoding="utf-8") as f:
            try:
                all_planes = json.load(f)
            except json.JSONDecodeError:
                return []

        filtered_planes = []
        for plane in all_planes:
            match = True
            for key, value in criteria.items():
                plane_value = plane.get(key)

                if isinstance(value, list):
                    if plane_value not in value:
                        match = False
                        break
                else:
                    if plane_value != value:
                        match = False
                        break

            if match:
                filtered_planes.append(plane)

        return filtered_planes

    def delete_planes_by_criteria(self, criteria: dict) -> int:
        """
        Удаляет самолеты, подходящие под критерии.
        :param criteria: критерий
        :return:
        """
        if not os.path.exists(self.filename):
            return 0

        with open(self.filename, "r", encoding="utf-8") as f:
            try:
                all_planes = json.load(f)
            except json.JSONDecodeError:
                return 0

        initial_count = len(all_planes)
        remaining_planes = [
            plane for plane in all_planes if not all(plane.get(key) == value for key, value in criteria.items())
        ]

        deleted_count = initial_count - len(remaining_planes)

        if deleted_count > 0:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(remaining_planes, f, ensure_ascii=False, indent=4)

        return deleted_count
