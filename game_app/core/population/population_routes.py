from flask import Blueprint, request, jsonify, current_app, g
from .models import Population
from ..province.models import Province
from .services import create_populations_for_province
from ..extensions import db
from ..common.auth_decorators import require_auth_token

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


population_route_bp.add_url_rule(
    "/<int:province_id>/populate",
    view_func=populate_province,
    methods=["POST"]
)
