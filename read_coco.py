import json
import sys
from validators import is_type
from validators import get_errors_key_value
from validators import get_errors_resolution
from validators import get_errors_annotation

# Функция преоброзавния json файла в объекты Python
def load_coco(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data, None
    except FileNotFoundError:
        return None, f"Ошибка: файл {path} не найден"
    except json.JSONDecodeError:
        return None, f"Ошибка: файл {path} поврежден"
    except OSError:
        return None, f"Ошибка: не удалось прочитать файл {path}"
    except ValueError:
        return None, f"Ошибка: не удалось декодировать файл {path}"

# Функция проверки COCO датасета
def validate_coco(data):
    errors = []
    images_by_id = {}
    annotations_by_id = set()

    if type(data) is not dict:
        errors.append(f"Ошибка: тип данных датасета {type(data)}")
        return errors

    errors_structure_data = get_errors_key_value(0, data, "data", "images", "list")
    if not errors_structure_data:
        for index, image in enumerate(data["images"]):
            image_dict_type = is_type(data["images"], index, "dict")
            if not image_dict_type:
                errors.append(f"Ошибка: изображение с индексом {index} другого типа данных")
                continue

            errors_id = get_errors_key_value(index, image, "изображение", "id", "int")
            errors.extend(errors_id)

            image_id = index if errors_id else image["id"]
            
            if not errors_id and image_id in images_by_id:
                errors.append(f"Ошибка: изображение уже добавлено с id: {image_id}")
            elif not errors_id:
                images_by_id[image_id] = image

            errors_file_name = get_errors_key_value(index, image, "изображение", "file_name", "str")
            errors.extend(errors_file_name)
            
            errors_resolution = get_errors_resolution(image, index)
            errors.extend(errors_resolution)
    else:
        errors.extend(errors_structure_data)

    errors_structure_data = get_errors_key_value(1, data, "data", "annotations", "list")
    if not errors_structure_data:
        for index, annotation in enumerate(data["annotations"]):
            annotation_dict_type = is_type(data["annotations"], index, "dict")
            if not annotation_dict_type:
                errors.append(f"Ошибка: аннотация с индексом {index} другого типа данных")
                continue

            errors_id = get_errors_key_value(index, annotation, "аннотация", "id", "int")
            errors.extend(errors_id)

            annotation_id = index if errors_id else annotation["id"]
            errors_annotation = get_errors_annotation(annotation, annotation_id, images_by_id)

            if not errors_id and annotation_id in annotations_by_id:
                errors.append(f"Ошибка: аннотация уже добавлена с id: {annotation_id}")
            elif not errors_id:
                annotations_by_id.add(annotation_id)

            errors.extend(errors_annotation)
    else:
        errors.extend(errors_structure_data)
        return errors

    return errors

# Открытие файла через терминал с выводом ошибок датасета
if __name__ == "__main__":
    if len(sys.argv) == 2:
        data, error = load_coco(sys.argv[1])

        if error is None:
            errors = validate_coco(data)
            if errors:
                for error in errors:
                    print(error)
                sys.exit(1)
            else:
                print("Проверка завершена, ошибок не обнаружено")
                sys.exit(0)
        else:
            print(error)
            sys.exit(2)
    else:
        print("Ошибка: укажите на JSON-файл")
        sys.exit(2)