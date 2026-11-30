import json
import os

_ROMAN_SETTLEMENTS = None

def load_roman_settlements():
    global _ROMAN_SETTLEMENTS

    #Check if global has been loaded already
    if _ROMAN_SETTLEMENTS is not None:
        return _ROMAN_SETTLEMENTS

    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    data_path = os.path.join(base_dir, "data", "roman_settlements.json")

    #Otherwise load from data folder
    with open(data_path, "r", encoding="utf-8") as f:
        _ROMAN_SETTLEMENTS = json.load(f)

    return _ROMAN_SETTLEMENTS
