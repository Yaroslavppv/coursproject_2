import pytest

from src.aeroplane import Aeroplane


@pytest.fixture
def sample_planes():
    """Создает пару объектов для тестов сравнения и фильтрации"""
    p1 = Aeroplane(icao24="abc1", callsign="FAST1", velocity=250.0, geo_altitude=10000.0)
    p2 = Aeroplane(icao24="abc2", callsign="SLOW2", velocity=150.0, geo_altitude=5000.0)
    p3 = Aeroplane(icao24="abc3", callsign="SAME3", velocity=150.0, geo_altitude=5000.0)
    return [p1, p2, p3]


# 1. Тест парсинга из сырого ответа OpenSky
def test_cast_to_object_list():
    raw_data = {
        "states": [
            [
                "4b1813",
                "SWR123  ",
                "Switzerland",
                1700000000,
                1700000000,
                8.5,
                47.3,
                10000,
                False,
                220.5,
                180,
                0.5,
                None,
                10100.5,
                "1234",
                False,
                0,
            ]
        ]
    }
    planes = Aeroplane.cast_to_object_list(raw_data)

    assert len(planes) == 1
    assert planes[0].icao24 == "4b1813"
    assert planes[0].callsign == "SWR123"
    assert planes[0].velocity == 220.5
    assert planes[0].geo_altitude == 10100.5


def test_cast_to_object_list_empty():
    assert Aeroplane.cast_to_object_list({}) == []
    assert Aeroplane.cast_to_object_list({"states": None}) == []


# 2. Тесты сравнения высоты
def test_compare_altitude(sample_planes):
    p1, p2, p3 = sample_planes
    assert "FAST1 летит выше SLOW2 на 5000.0 м." in p1.compare_altitude(p2)
    assert "SLOW2 летит ниже FAST1 на 5000.0 м." in p2.compare_altitude(p1)
    assert "Самолеты летят на одной высоте." in p2.compare_altitude(p3)


# 3. Тесты сравнения скорости
def test_compare_velocity(sample_planes):
    p1, p2, p3 = sample_planes
    assert "FAST1 летит быстрее SLOW2 на 100.0 м/с." in p1.compare_velocity(p2)
    assert "FAST1 летит быстрее SLOW2 на 100.0 м/с." in p2.compare_velocity(p1)
    assert "Самолеты летят с одинаковой скоростью." in p2.compare_velocity(p3)


# 4. Тест фильтрации по высоте
def test_get_aeroplanes_by_altitude(sample_planes):
    filtered = Aeroplane.get_aeroplanes_by_altitude(sample_planes, (4000, 6000))
    assert len(filtered) == 2
    assert all(p.callsign in ["SLOW2", "SAME3"] for p in filtered)


# 5. Тест получения ТОП-N самолетов
def test_get_top_aeroplanes(sample_planes):
    top_fast = Aeroplane.get_top_aeroplanes(sample_planes, 1, sort_by="velocity")
    assert top_fast[0].callsign == "FAST1"

    top_high = Aeroplane.get_top_aeroplanes(sample_planes, 2, sort_by="geo_altitude")
    assert top_high[0].callsign == "FAST1"
    assert top_high[1].callsign in ["SLOW2", "SAME3"]


# 6. Тест преобразования в словарь
def test_to_dict(sample_planes):
    plane_dict = sample_planes[0].to_dict()
    assert plane_dict["icao24"] == "abc1"
    assert isinstance(plane_dict, dict)
    assert "velocity" in plane_dict
