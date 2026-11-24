# Проверка на числовой тип данных
def is_numerical_type(element, key, expected_type):
    if expected_type == "int":
        if isinstance(element[key], int) and not isinstance(element[key], bool):
            return True
    elif expected_type == "number":
        if isinstance(element[key], (int, float)) and not isinstance(element[key], bool):
            return True
     
    
    return False

# Проверка на корректность бокса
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

# Проверка аннотации на наличие и корректность обязательных ключей и значений
def get_errors_bbox(annotation, annotation_id):
    errors = []
    
    if "bbox" not in annotation:
        errors.append(f"Ошибка: у аннотации {annotation_id} отсутствует bbox")

    elif not isinstance(annotation["bbox"], list):
        errors.append(f"Ошибка: аннотация {annotation_id} содержит bbox другого типа данных")

    elif len(annotation["bbox"]) != 4:
        errors.append(f"Ошибка: аннотация {annotation_id} содержит bbox неправильной длины")
    else:
        for index, bbox_element in enumerate(annotation["bbox"]):
            if not is_numerical_type(annotation["bbox"], index, "number"):
                errors.append(f"Ошибка: аннотация {annotation_id} содержит параметр bbox другого типа данных")
                break

    return errors

def get_errors_annotation(annotation, annotation_id, images_by_id):
    errors = []

    if "image_id" in annotation:
        if annotation["image_id"] in images_by_id:
            errors_resolution = get_errors_resolution(annotation["image_id"], images_by_id)
            errors_bbox = get_errors_bbox(annotation, annotation_id)

            if not errors_resolution and not errors_bbox:
                valid_box = is_valid_box(images_by_id[annotation["image_id"]]["width"], images_by_id[annotation["image_id"]]["height"], annotation["bbox"][0], annotation["bbox"][1], annotation["bbox"][2], annotation["bbox"][3])
                
                if not valid_box:
                    errors.append(f"Ошибка: аннотация {annotation_id} содержит некорректный Bounding Box")
            else:
                errors.extend(errors_bbox)
        else:
            errors.append(f"Ошибка: аннотация {annotation_id} ссылается на несуществующее изображение {annotation["image_id"]}")
    else:
        errors.append(f"Ошибка: у аннотации отсутствует привязка изображения")
        
    return errors

def get_errors_resolution(image_id, images):
    errors = []

    if "width" not in images[image_id]:
        errors.append(f"Ошибка: у изображения {image_id} отсутствует ключ <width>")
    elif images[image_id]["width"] is None:
        errors.append(f"Ошибка: у изображения {image_id} отсутствует значение ключа <width>")
    elif not is_numerical_type(images[image_id], "width", "int"):
        errors.append(f"Ошибка: у изображения {image_id} <width> тип данных не int")
    elif images[image_id]["width"] < 0:
        errors.append(f"Ошибка: у изображения {image_id} отрицательное значение <width>")
    elif images[image_id]["width"] == 0:
        errors.append(f"Ошибка: у изображения {image_id} значение <width> равно нулю")

    if "height" not in images[image_id]:
        errors.append(f"Ошибка: у изображения {image_id} отсутствует ключ <height>")
    elif images[image_id]["height"] is None:
        errors.append(f"Ошибка: у изображения {image_id} отсутствует значение ключа <height>")
    elif not is_numerical_type(images[image_id], "height", "int"):
        errors.append(f"Ошибка: у изображения {image_id} <height> тип данных не int")
    elif images[image_id]["height"] < 0:
        errors.append(f"Ошибка: у изображения {image_id} отрицательное значение <height>")
    elif images[image_id]["height"] == 0:
        errors.append(f"Ошибка: у изображения {image_id} значение <height> равно нулю")

    return errors
