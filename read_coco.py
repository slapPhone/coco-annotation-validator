import json
import sys
from validators import get_errors_annotation
from validators import get_errors_resolution

# Функция преоброзавния json файла в объекты Python
def load_coco(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data
    except FileNotFoundError:
        print(f"Ошибка: файл {path} не найден")
    except json.JSONDecodeError:
        print(f"Ошибка: файл {path} поврежден")

# Функция проверки COCO датасета
def validate_coco(data):
    errors = []
    images_by_id = {}
    annotations_by_id = []

    if "images" in data:
        if data["images"] is not None:
            for index, image in enumerate(data["images"]):
                if "id" not in image:
                    errors.append(f"Ошибка: изображение не имеет ключ id, индекс: {index}")

                    errors_resolution = get_errors_resolution(index, data["images"])
                    if errors_resolution:
                        errors.extend(errors_resolution)
                elif image["id"] is None:
                    errors.append(f"Ошибка: у изображения не указано значение id, индекс: {index}")

                    errors_resolution = get_errors_resolution(index, data["images"])
                    if errors_resolution:
                        errors.extend(errors_resolution)
                elif image["id"] in images_by_id:
                    errors.append(f"Ошибка: изображение уже добавлено с id: {image["id"]}")
                else:
                    images_by_id[image["id"]] = image

                    errors_resolution = get_errors_resolution(image["id"], images_by_id)
                    if errors_resolution:
                        errors.extend(errors_resolution)
        else:
            errors.append(f"Ошибка: в датасете отсутствуют изображения")
    else:
        errors.append(f"Ошибка: в датасете нет раздела изображений")

    if "annotations" in data:
        if data["annotations"] is not None:
            for index, annotation in enumerate(data["annotations"]):
                if "id" not in annotation:
                    errors.append(f"Ошибка: аннотация не имеет ключ id, индекс: {index}")

                    errors_annotation = get_errors_annotation(annotation, index, images_by_id)
                    if errors_annotation:
                        errors.extend(errors_annotation)
                elif annotation["id"] is None:
                    errors.append(f"Ошибка: у аннотации не указано значение id, индекс: {index}")

                    errors_annotation = get_errors_annotation(annotation, index, images_by_id)
                    if errors_annotation:
                        errors.extend(errors_annotation)
                elif annotation["id"] in annotations_by_id:
                    errors.append(f"Ошибка: аннотация уже добавлена с id: {annotation["id"]}")
                else:
                    annotations_by_id.append(annotation["id"])

                    errors_annotation = get_errors_annotation(annotation, annotation["id"], images_by_id)
                    if errors_annotation:
                        errors.extend(errors_annotation)
        else:
            errors.append(f"Ошибка: в датасете отсутствуют аннотации")
    else:
        errors.append(f"Ошибка: в датасете нет раздела аннотаций")

    return errors

# Открытие файла через терминал с выводом ошибок датасета
if __name__ == "__main__":
    if len(sys.argv) == 2:
        data = load_coco(sys.argv[1])
    
        if data is not None:
            errors = validate_coco(data)
            if errors:
                for error in errors:
                    print(error)
            else:
                print("Проверка завершена, ошибок не обнаружено")
    else:
        print("Ошибка: укажите путь к JSON-файлу")