from pathlib import Path
from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import text
from app.config import Config, get_llm_status
from app.extensions import REVOKED_JTIS, db, jwt
from app.routes import ALL_BLUEPRINTS


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(_jwt_header, jwt_payload):
        return jwt_payload.get("jti") in REVOKED_JTIS

    @jwt.unauthorized_loader
    def missing_token(_err):
        return jsonify({"error": "Authentication required. Missing bearer token."}), 401

    @jwt.invalid_token_loader
    def invalid_token(_err):
        return jsonify({"error": "Invalid authentication token."}), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        return jsonify({"error": "Authentication token has expired. Please sign in again."}), 401

    @jwt.revoked_token_loader
    def revoked_token(_header, _payload):
        return jsonify({"error": "Token has been revoked. Please sign in again."}), 401

    @app.errorhandler(413)
    def file_too_large(_err):
        return jsonify({"error": "Uploaded file exceeds the maximum allowed size (5 MB)."}), 413

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(500)
    def server_error(_err):
        db.session.rollback()
        return jsonify({"error": "An internal server error occurred."}), 500

    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        db_status = "connected"
        db_dialect = db.engine.dialect.name
        try:
            db.session.execute(text("SELECT 1"))
        except Exception as exc:
            db_status = f"error: {str(exc)}"
        return jsonify(
            {
                "status": "ok" if db_status == "connected" else "degraded",
                "service": "PlaceMentor AI API",
                "database": {"status": db_status, "dialect": db_dialect},
                "llm": get_llm_status(app.config),
            }
        ), 200

    with app.app_context():
        from app import models  # noqa: F401
        db.create_all()

    return app
