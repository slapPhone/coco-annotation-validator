import json
import sys
from first_program import is_valid_box
from first_program import get_errors_annotation

def load_coco(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data
    except FileNotFoundError:
        print(f"Ошибка: файл {path} не найден")
    except json.JSONDecodeError:
        print(f"Ошибка: файл {path} поврежден")

def validate_coco(data):
    errors = []
    images_by_id = {}

    for image in data["images"]:
        if image["id"] in images_by_id:
            errors.append(f"Ошибка: изображение уже добавлено с идентификатором {image["id"]}")
        else:
            images_by_id[image["id"]] = image

    for annotation in data["annotations"]:
        annotation_errors = get_errors_annotation(annotation, images_by_id)
        if annotation_errors:
            errors.extend(annotation_errors)
        else:
            if annotation["image_id"] in images_by_id:
                box_true = is_valid_box(images_by_id[annotation["image_id"]]["width"], images_by_id[annotation["image_id"]]["height"], annotation["bbox"][0], annotation["bbox"][1], annotation["bbox"][2], annotation["bbox"][3])
                
                if not box_true:
                    errors.append(f"Ошибка: аннотация {annotation["id"]} содержит некорректный Bounding Box")
    
    return errors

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