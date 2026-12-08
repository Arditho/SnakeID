import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
CHARACTERISTICS_PATH = BASE_DIR / "characteristics.json"


def load_characteristics():
    with open(
        CHARACTERISTICS_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def get_characteristics(class_id):
    data = load_characteristics()
    return data.get(class_id, {})