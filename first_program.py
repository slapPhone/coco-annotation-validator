def is_valid_box(image_width, image_height, x, y, width, height):
    if image_width <= 0 or image_height <= 0:
        return False

    if x < 0 or y < 0:
        return False

    if width <= 0 or height <= 0:
        return False

    if x + width > image_width or y + height > image_height:
        return False

    return True

def get_errors_annotation(annotation, images_by_id):
    errors = []
    
    if "bbox" not in annotation:
        errors.append(f"Ошибка: у аннотации {annotation["id"]} отсутствует bbox")

    elif not isinstance(annotation["bbox"], list):
        errors.append(f"Ошибка: аннотация {annotation["id"]} содержит bbox другого типа данных")

    elif len(annotation["bbox"]) != 4:
        errors.append(f"Ошибка: аннотация {annotation["id"]} содержит bbox неправильной длины")
    else:
        for bbox_element in annotation["bbox"]:
            if not isinstance(bbox_element, (int, float)) or isinstance(bbox_element, bool):
                errors.append(f"Ошибка: аннотация {annotation["id"]} содержит параметр bbox другого типа данных")
                break
    
    if annotation["image_id"] not in images_by_id:
        errors.append(f"Ошибка: аннотация {annotation["id"]} ссылается на несуществующее изображение {annotation["image_id"]}")

    return errors
