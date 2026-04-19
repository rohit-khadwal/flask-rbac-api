import functools
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from .models import User


def require_role(*roles):
    """
    Decorator to enforce role-based access control on a route.
    Usage: @require_role("admin") or @require_role("admin", "ops")
    Must be applied after @jwt_required().
    """
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            identity = get_jwt_identity()
            user = User.query.get(identity)
            if not user or not any(user.has_role(r) for r in roles):
                return jsonify({"error": "Forbidden: insufficient privileges"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
