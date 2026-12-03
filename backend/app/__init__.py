from flask import Flask, jsonify
from .config import Config
from .extensions import db, oauth

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=app.config["GOOGLE_CLIENT_ID"],
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )

    from . import models  # noqa: F401

    with app.app_context():
        db.create_all()

    from .routes.auth import bp as auth_bp
    from .routes.comments import bp as comments_bp
    from .routes.health import bp as health_bp
    from .routes.library import bp as library_bp
    from .routes.search import bp as search_bp
    from .routes.tags import bp as tags_bp
    from .routes.stats import bp as stats_bp

    for blueprint in (health_bp, auth_bp, search_bp, library_bp, comments_bp, tags_bp, stats_bp):
        app.register_blueprint(blueprint, url_prefix="/api")

    @app.errorhandler(404)
    def not_found(_):
        return jsonify(error="Non trovato"), 404

    return app