from flask import Blueprint, request, jsonify, current_app, g
from .models import Population
from ..province.models import Province
from .services import create_populations_for_province
from ..extensions import db
from ..common.auth_decorators import require_auth_token
from ..common.internal_decorators import internal_call_required

population_route_bp = Blueprint("population", __name__, url_prefix="/population")

@require_auth_token
def populate_province(province_id):
    if not request.is_json:
        return jsonify({"code": "Bad Request", "message": "Request Must Be JSON"}), 400

    data = request.get_json()


    province = Province.query.filter_by(id=province_id).first()
    is_owner = g.user_id == province.user_id
    is_admin = g.role == "admin"

    if province is None:
        return jsonify({"code": "Not Found", "message": "Province Not Found"})
    if not (is_owner or is_admin):
        return jsonify({"code": "Forbidden", "message": "Operation Not Allowed"}), 403

    if province.difficulty:
        difficulty = province.difficulty 
    else: difficulty = "medium"

    populations = create_populations_for_province(province, difficulty)

    db.session.commit()

    return jsonify({
        "province_id": province.id,
        "province_name": province.name,
        "difficulty": difficulty,
        "created": [
            {
                "id": p.id,
                "region_type": p.region_type,
                "region_name": p.region_name,
                "population_size": p.population_size,
                "growth_rate": p.growth_rate,
                "happiness": p.happiness,
            }
            for p in populations
        ],
    }), 201

@require_auth_token
def get_population_region(province_id, population_id):
    province = Province.query.filter_by(id=province_id).first()
    if province is None:
        return jsonify({'code': 'Not Found', 'message': 'Province Not Found'}), 404
    
    is_owner = g.user_id == province.user_id
    is_admin = g.role == 'admin'
    if not (is_owner or is_admin):
            return jsonify({'code': 'Forbidden', 'message': 'You do not have permission to view this Population.'}), 403
    
    population = Population.query.filter_by(id=population_id, province_id=province_id).first()
    if population is None:
        return jsonify({'code': 'Not Found', 'message': 'Population Not Found'}), 404
    
    return_body = {
    "province": province.name,
    "region_type": population.region_type,
    "region_name": population.region_name,
    "population_size": population.population_size,
    "growth_rate": population.growth_rate,
    "happiness": population.happiness
    }

    return jsonify(return_body), 200

@internal_call_required
def update_population_for_province(province_id):
    if not request.is_json:
        return jsonify({'code': 'Bad Request', 'message': 'Request Must Be JSON'}), 400

    data = request.get_json() or {}

    province = Province.query.filter_by(id=province_id).first()
    if province is None:
        return jsonify({'code': 'Not Found', 'message': 'Province Not Found'}), 404

    populations = Population.query.filter_by(province_id=province_id).all()
    if not populations:
        return jsonify({
            "province": province.name,
            "current_turn": province.current_turn,
            "updated": 0,
            "updates": [],
            "message": "No Populations Found For This Province"
        }), 200

    updated_pops = []
    updated_count = 0

    for p in populations:
        # data keys are region_name strings
        updates = data.get(p.region_name)
        if not updates:
            continue

        region_changes = {
            "region_name": p.region_name,
            "changes": {}
        }

        if "happiness" in updates:
            old_value = p.happiness
            p.happiness = updates["happiness"]
            region_changes["changes"]["happiness"] = {
                "old": old_value,
                "new": p.happiness
            }

        if "growth_rate" in updates:
            old_value = p.growth_rate
            p.growth_rate = updates["growth_rate"]
            region_changes["changes"]["growth_rate"] = {
                "old": old_value,
                "new": p.growth_rate
            }

        if "population_size" in updates:
            old_value = p.population_size
            p.population_size = updates["population_size"]
            region_changes["changes"]["population_size"] = {
                "old": old_value,
                "new": p.population_size
            }

        if "region_name" in updates:
            old_value = p.region_name
            p.region_name = updates["region_name"]
            region_changes["changes"]["region_name"] = {
                "old": old_value,
                "new": p.region_name
            }

        if region_changes["changes"]:
            updated_pops.append(region_changes)
            updated_count += 1

    db.session.commit()

    return_body = {
        "province": province.name,
        "current_turn": province.current_turn,
        "updated": updated_count,
        "updates": updated_pops
    }
    return jsonify(return_body), 200
    
population_route_bp.add_url_rule(
    "/<int:province_id>/populate",
    view_func=populate_province,
    methods=["POST"]
)

population_route_bp.add_url_rule(
    "/<int:province_id>/<int:population_id>",
    view_func=get_population_region,
    methods=["GET"]
)

population_route_bp.add_url_rule(
    "/<int:province_id>",
    view_func=update_population_for_province,
    methods=["PATCH"]
)
