from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import SQLAlchemyError
from extensions import db
from models.user import User

user_bp = Blueprint("users", __name__, url_prefix="/users")

@user_bp.route("", methods=["POST"])
@user_bp.route("/register", methods=["POST"])
def register_user():
    """Create a new User in PostgreSQL from JSON input."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON request body is required"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    new_user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )
    try:
        db.session.add(new_user)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to create user"}), 500

    return jsonify(new_user.to_dict()), 201


@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Retrieve a single User by ID, or return 404 if not found."""
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    return jsonify(user.to_dict()), 200