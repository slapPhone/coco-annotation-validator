from read_coco import validate_coco
from read_coco import load_coco

def test_valid_coco():
    data = {
        "images": [
            {"id": 1, "width": 1920, "height": 1080}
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

def test_load_coco_file_missing(capsys):
    path = "missing.json"
    data = load_coco(path)

    captered = capsys.readouterr()

    assert data is None
    assert f"Ошибка: файл {path} не найден" in captered.out

def test_load_coco_file_broken(capsys):
    path = "broken.json"
    data = load_coco(path)

    captered = capsys.readouterr()

    assert data is None
    assert f"Ошибка: файл {path} поврежден" in captered.out