from .models import Population
from .name_generator import generate_settlements
from ..extensions import db

def create_populations_for_province(province, difficulty: str, seed: int | None = None) -> list[Population]:

    names_by_type = generate_settlements(difficulty, seed=seed)

    populations: list[Population] = []
    city_pop_value = 5000
    town_pop_value = 1000
    rural_pop_value = 500
    
    for region_type, names in names_by_type.items():
        if region_type == "city":
            population_size_value = city_pop_value
        elif region_type == "town":
            population_size_value = town_pop_value
        elif region_type == "rural":
            population_size_value = rural_pop_value
        else: population_size_value = 1000

        for name in names:
            pop = Population(
                province_id=province.id,
                region_type=region_type,
                region_name=name,
                population_size=population_size_value
            )
            db.session.add(pop)
            populations.append(pop)

    return populations
