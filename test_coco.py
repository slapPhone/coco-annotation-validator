from read_coco import validate_coco
from read_coco import load_coco
from validators import is_valid_box

def test_valid_coco():
    data = {
        "images": [
            {"id": 1, "file_name": "car_001.jpg", "width": 1920, "height": 1080}
        ],
        "annotations": [
            {"id": 10, "image_id": 1, "bbox": [100, 200, 400, 300]}
        ]
    }

    errors = validate_coco(data)

    assert errors == []

def test_missing_image():
    data = {
        "images": [
            {
            "id": 1, 
            "width": 1920, 
            "height": 1080
            }
        ],
        "annotations": [
            {
            "id": 1,
            "image_id": 999,
            "bbox": [10, 10, 10, 10]
            }
        ]
    }

    errors = validate_coco(data)
    if errors:
        for error in errors:
            print(error)
    else:
        print("Проверка завершена, ошибок не обнаружено")

    assert f"Ошибка: аннотация {data["annotations"][0]["id"]} ссылается на несуществующее изображение {data["annotations"][0]["image_id"]}" in errors

def test_load_coco_file_missing():
    path = "missing.json"
    data, error = load_coco(path)

    assert data is None
    assert error == f"Ошибка: файл {path} не найден"

def test_load_coco_file_broken():
    path = "broken.json"
    data, error = load_coco(path)

    assert data is None
    assert error == f"Ошибка: файл {path} поврежден"

def test_missing_annotation_id():
    data = {
        "images": [
            {
            "id": 1, 
            "width": 1920, 
            "height": 1080
            }
        ],
        "annotations": [
            {
            "image_id": 1,
            "bbox": [1000, 10, 921, 10]
            },
            {
            "id": None,
            "image_id": 1,
            "bbox": [1000, 10, 921, 10]
            }
        ]
    }

    errors = validate_coco(data)

    assert f"Ошибка: некорректная структура json файла - аннотация не имеет ключ <id> с индексом: 0" in errors
    assert f"Ошибка: аннотация не имеет значение ключа <id>, индекс: 1" in errors
    assert f"Ошибка: аннотация 0 содержит некорректный Bounding Box" in errors

def test_missing_image_width():
    data = {
        "images": [
            {
            "id": 1,
            "height": 1080
            },
            {
            "id": 2,
            "width": [],
            "height": 1080
            }
        ],
        "annotations": [
            {
            "id": 1,
            "image_id": 1,
            "bbox": [1000, 10, 921, 10]
            }
        ]
    }

    errors = validate_coco(data)

    assert "Ошибка: некорректная структура json файла - изображение не имеет ключ <width> с индексом: 0" in errors
    assert "Ошибка: изображение содержит некорректный тип данных у ключа width, индекс: 1" in errors

def test_missing_image_id():
    data = {
        "images": [
            {
            "width": 1920, 
            "height": 1080
            },
            {
            "id": None,
            "width": 1920, 
            "height": 1080
            }
        ],
        "annotations": [
            {
            "id": 1,
            "image_id": 1,
            "bbox": [1000, 10, 921, 10]
            }
        ]
    }

    errors = validate_coco(data)

    assert f"Ошибка: некорректная структура json файла - изображение не имеет ключ <id> с индексом: 0" in errors
    assert f"Ошибка: изображение не имеет значение ключа <id>, индекс: 1" in errors

def test_zero_image_dimensions():
    data = {
        "images": [
            {
            "id": 1,
            "width": 0, 
            "height": 1080
            },
            {
            "id": 2,
            "width": 1920, 
            "height": 0
            }
        ],
        "annotations": []
    }

    errors = validate_coco(data)

    assert f"Ошибка: у изображения с индексом {0} значение <width> равно нулю" in errors
    assert f"Ошибка: у изображения с индексом {1} значение <height> равно нулю" in errors

def test_invalid_bbox_without_image():
    data = {
        "images": [],
        "annotations": [
            {
            "id": 1,
            "image_id": 1,
            "bbox": [0, 0, -1, 10]
            }
        ]
    }

    errors = validate_coco(data)

    assert f"Ошибка: аннотация {data["annotations"][0]["id"]} ссылается на несуществующее изображение {data["annotations"][0]["image_id"]}" in errors
    assert f"Ошибка: аннотация {data["annotations"][0]["id"]} содержит некорректный параметр bbox с индексом 2" in errors
    assert len(errors) == 2

def test_load_coco_valid():
    path = "example.json"
    data, error = load_coco(path)

    assert type(data) is dict
    assert error is None
    assert "images" in data
    assert "annotations" in data
    assert type(data["images"]) is list
    assert type(data["annotations"]) is list

def test_bbox_large_numbers():
    image_width = [100, 100, 100, 10**401]
    image_height = 100
    width = [20.5, 20.5, 10.5, 10.5]
    height = 10
    x = [10, 90, 10**400, 10**400]
    y = 0
    result = []

    for index, value in enumerate(image_width):
        result.append(is_valid_box(value, image_height, x[index], y, width[index], height))

    assert [True, False, False, True] == result