from unittest.mock import MagicMock, patch

import pytest

from src.api import APIAdapter


@pytest.fixture
def adapter():
    return APIAdapter()


# Тест 1: Успешный сценарий
def test_get_aeroplanes_success(adapter):
    mock_geo_data = [{"boundingbox": ["41.0", "51.0", "-5.0", "10.0"]}]

    mock_sky_data = {
        "states": [
            ["icao24", "callsign", "origin_country", 12345, 12345, 0, 0, 0, True, 0, 0, 0, None, 0, None, False, 0]
        ]
    }

    with patch("requests.get") as mock_get:
        mock_get.side_effect = [
            MagicMock(status_code=200, json=lambda: mock_geo_data),
            MagicMock(status_code=200, json=lambda: mock_sky_data),
        ]

        result = adapter.get_aeroplanes("France")

        assert result == mock_sky_data
        assert len(result["states"]) == 1
        assert mock_get.call_count == 2


# Тест 2: Страна не найдена в Nominatim
def test_get_aeroplanes_country_not_found(adapter):
    with patch("requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=200, json=lambda: [])

        result = adapter.get_aeroplanes("UnknownCountry")

        assert result is None
        mock_get.assert_called_once()  # До OpenSky дело не дошло


# Тест 3: Ошибка сервера Nominatim
def test_get_aeroplanes_nominatim_error(adapter):
    with patch("requests.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=500)

        result = adapter.get_aeroplanes("France")

        assert result is None


# Тест 4: Ошибка OpenSky
def test_get_aeroplanes_opensky_error(adapter):
    mock_geo_data = [{"boundingbox": ["0", "1", "0", "1"]}]

    with patch("requests.get") as mock_get:
        mock_get.side_effect = [MagicMock(status_code=200, json=lambda: mock_geo_data), MagicMock(status_code=429)]

        result = adapter.get_aeroplanes("France")

        assert result is None


# Тест 5: Проверка обработки исключений
def test_get_aeroplanes_exception(adapter):
    with patch("requests.get", side_effect=Exception("Connection lost")):
        result = adapter.get_aeroplanes("France")
        assert result is None
