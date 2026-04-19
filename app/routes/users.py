from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from ..models import User, Role
from ..extensions import db
from ..rbac import require_role
from ..cache import cache_response, invalidate_cache

users_bp = Blueprint("users", __name__)


@users_bp.get("/")
@jwt_required()
@require_role("admin", "ops")
@cache_response(ttl=60, key_prefix="users")
def list_users():
    users = User.query.all()
    return [u.to_dict() for u in users], 200


@users_bp.get("/<int:user_id>")
@jwt_required()
@cache_response(ttl=120, key_prefix="user")
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return user.to_dict(), 200


@users_bp.patch("/<int:user_id>/activate")
@jwt_required()
@require_role("admin")
def toggle_active(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    invalidate_cache(f"user*:{user_id}*")
    invalidate_cache("users*")
    return jsonify({"user_id": user_id, "is_active": user.is_active}), 200


@users_bp.post("/<int:user_id>/roles/<int:role_id>")
@jwt_required()
@require_role("admin")
def assign_role(user_id, role_id):
    user = User.query.get_or_404(user_id)
    role = Role.query.get_or_404(role_id)
    if role in user.roles:
        return jsonify({"error": "Role already assigned"}), 409
    user.roles.append(role)
    db.session.commit()
    invalidate_cache(f"user*:{user_id}*")
    return jsonify(user.to_dict()), 200


@users_bp.delete("/<int:user_id>/roles/<int:role_id>")
@jwt_required()
@require_role("admin")
def revoke_role(user_id, role_id):
    user = User.query.get_or_404(user_id)
    role = Role.query.get_or_404(role_id)
    if role not in user.roles:
        return jsonify({"error": "Role not assigned to user"}), 404
    user.roles.remove(role)
    db.session.commit()
    invalidate_cache(f"user*:{user_id}*")
    return jsonify(user.to_dict()), 200
