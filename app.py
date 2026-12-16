from flask import Flask, jsonify
from sqlalchemy import text
from config import Config
from extensions import db, migrate
import models  # noqa: F401 - ensures Flask-Migrate detects all models
from routes.product_routes import product_bp
from routes.user_routes import user_bp
from routes.auth_routes import auth_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize SQLAlchemy and Flask-Migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Register route blueprints
    app.register_blueprint(product_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(auth_bp)

    @app.route("/", methods=["GET"])
    def health_check():
        # Live DB verification query
        db.session.execute(text("SELECT 1"))
        return jsonify({"message": "RevoShop API and database connected!"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))