import requests
from flask import Blueprint, jsonify, request, g, current_app
from ...population.population_routes import update_population_for_province
from ..auth_decorators import require_auth_token
from ...province.models import Province
from ...population.models import Population

base_game_bp = Blueprint("roman-province", __name__, url_prefix="/")

def load_game():
    print("Loading Game Called")
    return "Loading Game..."

def route_health_check():
    print("Health Route Called")
    return jsonify({"status": "ok"}), 200

@require_auth_token
def end_turn_updates():
    if not request.is_json:
        return jsonify({'code': 'Bad Request', 'message': 'Request Must Be JSON'}), 400
    data = request.get_json()
    province_id = data.get('province_id')

    province = Province.query.filter_by(id=province_id).first()
    if province is None:
        return jsonify({'code': 'Not Found', 'message': 'Province Not Found'}), 404
    
    is_owner = g.user_id == province.user_id
    is_admin = g.role == 'admin'

    if not (is_owner or is_admin):
        return jsonify({'code': 'Forbidden', 'message': 'You Do Not Have Permission To Perform This Action'}), 403

    populations = Population.query.filter_by(province_id=province_id).all()
    if not populations:
        return jsonify({'code': 'Population Error', 'message': 'Populations for this Province Not Found. Please Contact Administrator With Province ID and current_turn ready...'}), 500
    population_service_body = {}
    for pop in populations: 
        new_pop_size = int(pop.population_size * (1 + pop.growth_rate))
        new_growth_rate = pop.growth_rate
        if pop.growth_rate >= 0.75:
            new_growth_rate = float(new_growth_rate - 0.05)
        new_happiness = pop.happiness
        if pop.happiness >= 80:
            new_happiness = new_happiness - 5
        elif pop.happiness <= 45: 
            new_happiness = new_happiness - 15
        else: new_happiness = new_happiness - 7
        new_happiness = max(0, min(99, new_happiness))
        updated_population_values = {
            "happiness": new_happiness,
            "growth_rate": new_growth_rate,
            "population_size": new_pop_size
        }
        population_service_body[pop.region_name] = updated_population_values

    internal_token = current_app.config.get("INTERNAL_SERVICE_TOKEN", "")
    base_url = current_app.config.get("INTERNAL_BASE_URL", "http://127.0.0.1:5000")

    pop_r = requests.patch(
        f"{base_url}/population/{province_id}",
        json=population_service_body,
        headers={"X-Internal-Token": internal_token}
    )
    return jsonify({
        "population_update_status": pop_r.status_code,
        "population_update_body": pop_r.json()
    }), 200

base_game_bp.add_url_rule(
    "/loading",
    view_func=load_game,
    methods=["GET"]
)

base_game_bp.add_url_rule(
    "/health",
    view_func=route_health_check,
    methods=["GET"]
)

base_game_bp.add_url_rule(
    "/end-turn",
    view_func=end_turn_updates,
    methods=["POST"]
)
