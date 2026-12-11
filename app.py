from flask import Flask, jsonify
from sqlalchemy import text
from config import Config
from extensions import db, migrate
import models # noqa: F401 - ensure Flask-Migrate detects all models
<<<<<<< HEAD
from routes.product_routes import product_bp
from routes.user_routes import user_bp
=======
from routes import product_bp, user_bp
>>>>>>> 7df7a5478934e38505ad07510fb806130a81f99b

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize SQLAlchemy and Flask-Migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # Register route Blueprints
    app.register_blueprint(product_bp)
    app.register_blueprint(user_bp)

    @app.route("/", methods=["GET"])
    def health_check():
        # Live DB verification query
        db.session.execute(text("SELECT 1"))
        return jsonify({"message": "RevoShop API and database connected"}), 200
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
    