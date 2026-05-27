import time
from abc import ABC, abstractmethod

import requests


class BaseAPIAdapter(ABC):
    """
    Базовый абстрактный класс для работы с api сервисов
    """

    @abstractmethod
    def __init__(self) -> None:
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> None:
        """
        Абстрактный метод для использования в наследуемых классах
        :return:
        """
        pass


class APIAdapter(BaseAPIAdapter):
    def __init__(self) -> None:
        """
        Инициализация класса
        """
        self.openstreetmap_url = "https://nominatim.openstreetmap.org/search"
        self.opensky_url = "https://opensky-network.org/api/states/all?"
        self.aeroplanes = None

    def get_aeroplanes(self, country: str) -> None:
        """
        Получение самолетов над указанной страной
        :param country: страна
        :return:
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
            " Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Referer": "https://openstreetmap.org",
        }

        params_geo = {"country": country, "format": "json", "limit": 1}

        try:
            time.sleep(1)
            response = requests.get(self.openstreetmap_url, params=params_geo, headers=headers, timeout=15)

            if response.status_code != 200:
                print(f"Nominatim ошибка: {response.status_code}")
                return

            data = response.json()
            if not data:
                print(f"Страна '{country}' не найдена.")
                return

            bbox = data[0].get("boundingbox")  # [lamin, lamax, lomin, lomax]

            params_sky = {
                "lamin": float(bbox[0]),
                "lamax": float(bbox[1]),
                "lomin": float(bbox[2]),
                "lomax": float(bbox[3]),
            }

            response_sky = requests.get(self.opensky_url, params=params_sky, timeout=15)

            if response_sky.status_code == 200:
                self.aeroplanes = response_sky.json()
                return self.aeroplanes
                # print(f"Успех! В небе над {country} сейчас {len(states) if states else 0} самолетов.")
            else:
                print(f"OpenSky ошибка: {response_sky.status_code} (возможно, сервер перегружен)")

        except requests.exceptions.JSONDecodeError:
            print("Ошибка: Сервер прислал пустой ответ или HTML. Попробуйте еще раз через минуту.")
        except Exception as e:
            print(f"Ошибка: {e}")

        return None


if __name__ == "__main__":
    api = APIAdapter()
    api.get_aeroplanes("France")
