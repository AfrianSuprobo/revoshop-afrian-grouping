from flask import Flask, jsonify                                                    # Import Flask and jsonify for creating the app and returning JSON responses
from sqlalchemy import text                                                         # Import text for executing raw SQL queries
from config import Config                                                           # Import the configuration class for the Flask app
from extensions import db, migrate                                                  # Import the SQLAlchemy and Migrate instances
import models                                                                       # noqa: F401 - ensures Flask-Migrate detects all models
from routes.product_routes import product_bp                                        # Import the product blueprint
from routes.user_routes import user_bp                                              # Import the user blueprint
from routes.auth_routes import auth_bp                                              # Import the auth blueprint
from routes.category_routes import category_bp                                      # Import the category blueprint
from routes.order_routes import order_bp                                            # Import the order blueprint


def create_app(config_overrides=None):                                              # Factory function to create and configure the Flask app
    app = Flask(__name__)                                                           # Create a Flask application instance
    app.config.from_object(Config)                                                  # Load configuration from the Config class
    if config_overrides:                                                            # Apply any configuration overrides if provided
        app.config.update(config_overrides)                                         # Update the app configuration with the provided overrides

    # Initialize SQLAlchemy and Flask-Migrate
    db.init_app(app)                                                                # Initialize SQLAlchemy with the app
    migrate.init_app(app, db)                                                       # Initialize Flask-Migrate with the app and database

    # Register route blueprints
    app.register_blueprint(product_bp)                                              # Register the product blueprint
    app.register_blueprint(user_bp)                                                 # Register the user blueprint
    app.register_blueprint(auth_bp)                                                 # Register the auth blueprint
    app.register_blueprint(category_bp)                                             # Register the category blueprint
    app.register_blueprint(order_bp)                                                # Register the order blueprint

    @app.route("/", methods=["GET"])                                                # Health check endpoint
    def health_check():                                                             # Live DB verification query to ensure database connectivity
        db.session.execute(text("SELECT 1"))                                        # Execute a simple query to verify database connectivity
        return jsonify({"message": "RevoShop API and database connected!"}), 200    # Return a success response indicating API and database connectivity

    return app                                                                      # Return the configured Flask app instance


app = create_app()                                                                  # Create and configure the Flask app instance using the factory function

if __name__ == "__main__":                                                          # Run the app if this file is executed directly
    app.run(debug=app.config.get("DEBUG", False))                                   # Start the Flask development server with debug mode based on configuration