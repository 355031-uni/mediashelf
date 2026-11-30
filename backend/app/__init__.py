from flask import Flask, jsonify
from .config import Config
from .extensions import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from . import models  # noqa: F401

    with app.app_context():
        db.create_all()

    from .routes.health import bp as health_bp
    from .routes.library import bp as library_bp
    from .routes.comments import bp as comments_bp

    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(library_bp, url_prefix="/api")
    app.register_blueprint(comments_bp, url_prefix="/api")

    @app.errorhandler(404)
    def not_found(_):
        return jsonify(error="Non trovato"), 404

    return app