from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from ..models import Role
from ..extensions import db
from ..rbac import require_role
from ..cache import cache_response, invalidate_cache

roles_bp = Blueprint("roles", __name__)


@roles_bp.get("/")
@jwt_required()
@cache_response(ttl=300, key_prefix="roles")
def list_roles():
    roles = Role.query.all()
    return [r.to_dict() for r in roles], 200


@roles_bp.post("/")
@jwt_required()
@require_role("admin")
def create_role():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "name is required"}), 400
    if Role.query.filter_by(name=name).first():
        return jsonify({"error": "Role already exists"}), 409

    role = Role(name=name, description=data.get("description", ""))
    db.session.add(role)
    db.session.commit()
    invalidate_cache("roles*")
    return jsonify(role.to_dict()), 201


@roles_bp.delete("/<int:role_id>")
@jwt_required()
@require_role("admin")
def delete_role(role_id):
    role = Role.query.get_or_404(role_id)
    db.session.delete(role)
    db.session.commit()
    invalidate_cache("roles*")
    return jsonify({"message": f"Role '{role.name}' deleted"}), 200
