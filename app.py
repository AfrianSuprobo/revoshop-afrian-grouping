from flask import Flask, jsonify
from sqlalchemy import text
from config import Config
from extensions import db, migrate
import models  # noqa: F401 - ensures Flask-Migrate detects all models
from routes.product_routes import product_bp
from routes.user_routes import user_bp
from routes.auth_routes import auth_bp
from routes.category_routes import category_bp
from routes.order_routes import order_bp


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    # Initialize SQLAlchemy and Flask-Migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Register route blueprints
    app.register_blueprint(product_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(order_bp)

    @app.route("/", methods=["GET"])
    def health_check():
        # Live DB verification query
        db.session.execute(text("SELECT 1"))
        return jsonify({"message": "RevoShop API and database connected!"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))