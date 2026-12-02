import math
from fractions import Fraction

# Проверка на ожидаемый тип данных
def is_type(element, key, expected_type):
    if expected_type == "number":
        if type(element[key]) is int:
            return True
        elif type(element[key]) is float and math.isfinite(element[key]):
            return True
    elif expected_type == "int":
        if type(element[key]) is int:
            return True
    elif expected_type == "str":
        if type(element[key]) is str:
            return True
    elif expected_type == "list":
        if type(element[key]) is list:
            return True
    elif expected_type == "dict": 
        if type(element[key]) is dict:
            return True
     
    return False

# Проверка значения ключа на наличие и тип данных
def get_errors_key_value(element_id, element, element_name, key, key_type):
    errors = []

    if key not in element:
        errors.append(f"Ошибка: некорректная структура json файла - {element_name} не имеет ключ <{key}> с индексом: {element_id}")
    elif element[key] is None:
        errors.append(f"Ошибка: {element_name} не имеет значение ключа <{key}>, индекс: {element_id}")
    elif is_type(element, key, key_type) is False:
        errors.append(f"Ошибка: {element_name} содержит некорректный тип данных у ключа {key}, индекс: {element_id}")

    return errors

# Проверка корректности параметров изображения
def get_errors_resolution(image, index):
    errors = []

    for key in ("width", "height"):
        errors_key_resolution = get_errors_key_value(index, image, "изображение", key, "int")
        if errors_key_resolution:
            errors.extend(errors_key_resolution)
        elif image[key] < 0:
            errors.append(f"Ошибка: у изображения с индексом {index} отрицательное значение <{key}>")
        elif image[key] == 0:
            errors.append(f"Ошибка: у изображения с индексом {index} значение <{key}> равно нулю")

    return errors

# Проверка аннотации на наличие и корректность обязательных ключей и значений
def get_errors_annotation(annotation, annotation_id, images_by_id):
    errors = []

    errors_bbox = get_errors_bbox(annotation, annotation_id)
    errors.extend(errors_bbox)

    errors_image_id = get_errors_key_value(annotation_id, annotation, "аннотация", "image_id", "int")
    if not errors_image_id:
        if annotation["image_id"] in images_by_id:
            errors_resolution = get_errors_resolution(images_by_id[annotation["image_id"]], annotation["image_id"])

            if not errors_resolution and not errors_bbox:
                valid_box = is_valid_box(images_by_id[annotation["image_id"]]["width"], images_by_id[annotation["image_id"]]["height"], annotation["bbox"][0], annotation["bbox"][1], annotation["bbox"][2], annotation["bbox"][3])
                
                if not valid_box:
                    errors.append(f"Ошибка: аннотация {annotation_id} содержит некорректный Bounding Box")
        else:
            errors.append(f"Ошибка: аннотация {annotation_id} ссылается на несуществующее изображение {annotation["image_id"]}")
    else:
        errors.extend(errors_image_id)

    return errors

# Проверка структуры бокса
def get_errors_bbox(annotation, annotation_id):
    errors = []

    errors_bbox = get_errors_key_value(annotation_id, annotation, "аннотация", "bbox", "list")
    if errors_bbox:
        errors.extend(errors_bbox)
    elif len(annotation["bbox"]) != 4:
        errors.append(f"Ошибка: аннотация {annotation_id} содержит bbox неправильной длины")
    else:
        for index, bbox_element in enumerate(annotation["bbox"]):
            if is_type(annotation["bbox"], index, "number"):
                if bbox_element >= 0 and index < 2:
                    continue
                elif bbox_element > 0 and index >=2:
                    continue
                else:
                    errors.append(f"Ошибка: аннотация {annotation_id} содержит некорректный параметр bbox с индексом {index}")
            else:
                errors.append(f"Ошибка: аннотация {annotation_id} содержит параметр нечислового типа данных bbox с индексом {index}")

    return errors

# Проверка геометрии бокса
def is_valid_box(image_width, image_height, x, y, width, height):
    if image_width <= 0 or image_height <= 0:
        return False

    if x < 0 or y < 0:
        return False

    if width <= 0 or height <= 0:
        return False

    if Fraction(x) + Fraction(width) > image_width or Fraction(y) + Fraction(height) > image_height:
        return False

    return True