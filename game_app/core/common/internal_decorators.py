from functools import wraps
from flask import request, current_app, jsonify

def internal_call_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        expected = current_app.config.get("INTERNAL_SERVICE_TOKEN")
        provided = request.headers.get("X-Internal-Token")

        if not expected or provided != expected:
            return jsonify({
                "code": "Forbidden",
                "message": "Internal Access Only"
            }), 403

        return f(*args, **kwargs)
    return wrapper
