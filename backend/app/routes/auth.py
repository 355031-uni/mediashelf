from authlib.integrations.flask_client import OAuthError
from flask import Blueprint, current_app, jsonify, redirect, session

from ..auth import current_user
from ..extensions import db, oauth
from ..models import User
from ..serializers import user_to_dict

bp = Blueprint("auth", __name__)


@bp.get("/auth/google/login")
def google_login():
    # Authlib genera "state" e "nonce", li salva nella sessione
    # e reindirizza l'utente alla pagina di consenso di Google.
    return oauth.google.authorize_redirect(current_app.config["OAUTH_REDIRECT_URI"])


@bp.get("/auth/google/callback")
def google_callback():
    try:
        # Verifica lo state, scambia il "code" con i token (server-to-server)
        # e valida l'id_token firmato da Google.
        token = oauth.google.authorize_access_token()
    except OAuthError:
        return redirect("/login?error=1")

    info = token.get("userinfo")
    if not info or not info.get("email") or not info.get("email_verified"):
        return redirect("/login?error=1")

    user = db.session.execute(
        db.select(User).filter_by(google_id=info["sub"])
    ).scalar_one_or_none()
    if user is None:
        user = db.session.execute(
            db.select(User).filter_by(email=info["email"])
        ).scalar_one_or_none()
    if user is None:
        user = User(email=info["email"])
        db.session.add(user)

    user.google_id = info["sub"]
    user.name = info.get("name")
    user.avatar_url = info.get("picture")
    db.session.commit()

    session.clear()
    session["user_id"] = user.id
    session.permanent = True
    return redirect("/")


@bp.get("/auth/me")
def me():
    user = current_user()
    return jsonify(user=user_to_dict(user) if user else None)


@bp.post("/auth/logout")
def logout():
    session.clear()
    return "", 204