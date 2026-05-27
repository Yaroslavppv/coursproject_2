import json
import os
from unittest.mock import MagicMock

import pytest

from src.file_manager import FileManager


@pytest.fixture
def temp_data_dir(tmp_path, monkeypatch):
    """Создает временную папку и заставляет FileManager использовать её вместо 'data'"""
    d = tmp_path / "data"
    d.mkdir()
    monkeypatch.setattr(FileManager, "__init__", lambda self, filename: setattr(self, "filename", str(d / filename)))
    return d


@pytest.fixture
def manager(temp_data_dir):
    m = FileManager("planes.json")
    with open(m.filename, "w", encoding="utf-8") as f:
        json.dump([], f)
    return m


# 1. Тест: Добавление, если файл внезапно исчез
def test_add_plane_file_not_found(manager):
    os.remove(manager.filename)
    mock_plane = MagicMock()
    mock_plane.to_dict.return_value = {"icao24": "1"}

    manager.add_plane(mock_plane)
    assert os.path.exists(manager.filename)


# 2. Тест: Обработка невалидного JSON в get_planes_by_criteria
def test_get_planes_corrupt_json(manager):
    with open(manager.filename, "w") as f:
        f.write("invalid json data")

    assert manager.get_planes_by_criteria({"country": "France"}) == []


# 3. Тест: Удаление, если файл не существует
def test_delete_planes_no_file(manager):
    os.remove(manager.filename)
    assert manager.delete_planes_by_criteria({"country": "France"}) == 0


# 4. Тест: Сложная фильтрация
def test_get_planes_complex_criteria(manager):
    p1 = {"country": "France", "on_ground": True}
    p2 = {"country": "Germany", "on_ground": False}
    p3 = {"country": "France", "on_ground": False}

    with open(manager.filename, "w") as f:
        json.dump([p1, p2, p3], f)

    criteria = {"country": ["France", "Germany"], "on_ground": False}
    results = manager.get_planes_by_criteria(criteria)
    assert len(results) == 2
    assert all(p["on_ground"] is False for p in results)


# 5. Тест: Удаление по критерию, который ничего не находит
def test_delete_planes_no_match(manager):
    with open(manager.filename, "w") as f:
        json.dump([{"icao24": "123"}], f)

    deleted = manager.delete_planes_by_criteria({"icao24": "999"})
    assert deleted == 0
    assert len(manager.get_planes_by_criteria({})) == 1


# 6. Тест: Проверка случая, когда в JSON не список
def test_add_plane_to_non_list_json(manager):
    with open(manager.filename, "w") as f:
        json.dump({"not_a": "list"}, f)

    mock_plane = MagicMock()
    mock_plane.to_dict.return_value = {"icao24": "1"}
    manager.add_plane(mock_plane)

    with open(manager.filename, "r") as f:
        data = json.load(f)
        assert isinstance(data, list)
        assert len(data) == 1
