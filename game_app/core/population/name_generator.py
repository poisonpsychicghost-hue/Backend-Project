import random
import datetime
from .name_pools import load_roman_settlements


DIFFICULTY_COUNTS = {
    "easy": {"city": 1, "town": 2, "rural": 3},
    "medium": {"city": 2, "town": 3, "rural": 5},
    "hard": {"city": 3, "town": 5, "rural": 7}
}


def generate_settlements(difficulty: str, seed: int | None = None) -> dict[str, list[str]]:
    name_pool = load_roman_settlements()

    difficulty_key = difficulty.strip().lower()
    if difficulty_key not in DIFFICULTY_COUNTS:
        raise ValueError(f"unknown difficulty {difficulty!r}")
    
    counts = DIFFICULTY_COUNTS[difficulty_key]

    if seed is not None:
        random.seed(seed)
    else:
        seed = str(datetime.datetime.now(datetime.UTC))
        random.seed(seed)

    city_names = random.sample(name_pool["city"], counts["city"])
    town_names = random.sample(name_pool["town"], counts["town"])
    rural_names = random.sample(name_pool["rural"], counts["rural"])
        
    province_name_list = {
            "city": city_names,
            "town": town_names,
            "rural": rural_names
        }
        
    return province_name_list

print("Easy Mode:", generate_settlements("easy"))
print("Medium Mode:", generate_settlements("medium"))
print("Hard Mode:", generate_settlements("hard"))