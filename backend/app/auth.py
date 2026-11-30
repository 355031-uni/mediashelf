from flask import g, jsonify, session

from .extensions import db
from .models import User


def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None


def require_login():
    """Usata come before_request: blocca ogni richiesta non autenticata."""
    user = current_user()
    if user is None:
        return jsonify(error="Non autenticato"), 401
    g.user = user


def get_current_user():
    return g.user