from src.aeroplane import Aeroplane
from src.api import APIAdapter
from src.file_manager import FileManager


def user_interaction():
    country = ""
    while not country.strip():
        country = input("Введите название страны: ")

    top_n = 0
    while True:
        user_input = input("Введите количество самолетов для вывода в топ N: ")
        if user_input.isdigit() and int(user_input) > 0:
            top_n = int(user_input)
            break
        print("Ошибка: введите целое положительное число.")

    filter_words = []
    while not filter_words:
        user_input = input("Введите названия стран для фильтрации (через пробел): ").strip()
        if user_input:
            filter_words = user_input.split()

    min_alt, max_alt = 0, 0
    while True:
        try:
            raw_input = input("Введите диапазон высот через тире или пробел (например, 5000 10000): ")
            parts = raw_input.replace("-", " ").split()

            if len(parts) == 2:
                min_alt = int(parts[0])
                max_alt = int(parts[1])

                if min_alt <= max_alt:
                    break
                else:
                    print("Ошибка: первое число должно быть меньше или равно второму.")
            else:
                print("Ошибка: введите ровно два числа.")
        except ValueError:
            print("Ошибка: введите корректные целые числа.")

    api = APIAdapter()
    aeroplanes_list = Aeroplane.cast_to_object_list(api.get_aeroplanes(country))

    json_saver = FileManager("sky_database.json")
    json_saver.add_plane(aeroplanes_list)

    filtered_aeroplanes = json_saver.get_planes_by_criteria({"country": filter_words})

    filtered_objects = [Aeroplane(**data) for data in filtered_aeroplanes]

    altitude_range = (min_alt, max_alt)

    ranged_aeroplanes = Aeroplane.get_aeroplanes_by_altitude(filtered_objects, altitude_range)

    top_aeroplanes = Aeroplane.get_top_aeroplanes(ranged_aeroplanes, top_n)

    print(f"\nТОП {top_n} самолетов в небе над {country}:")
    for p in top_aeroplanes:
        print(f"Позывной: {p.callsign} | Скорость: {p.velocity} м/с | Высота: {p.geo_altitude} м")


if __name__ == "__main__":
    user_interaction()
