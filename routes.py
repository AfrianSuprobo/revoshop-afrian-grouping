from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash
from extensions import db
from models import User

product_bp = Blueprint("products", __name__)
user_bp = Blueprint("user", __name__, url_prefix="/users")

# Warm-up hardcoded product data (list of dictionaries with consistent keys)
HARDCODED_PRODUCTS = [
    {
        "id": 1,
        "name": "iPhone 18 Pro Max Burgundy 2TB",
        "price": 1499.99,
        "stock": 20,
    },
    {
        "id": 2,
        "name": "Samsung Galaxy Z Fold8",
        "price": 1299.99,
        "stock": 15,
    },
    {
        "id": 3,
        "name": "iPad Pro M6 1TB",
        "price": 899.99,
        "stock": 10,
    },
    {
        "id": 4,
        "name": "Nike Running Shoes",
        "price": 120.00,
        "stock": 50,
    },
]


@product_bp.route("/products", methods=["GET"])
def get_products():
    """Return the list of hardcoded products as JSON response"""
    return jsonify(HARDCODED_PRODUCTS), 200


@product_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """Filter hardcoded products by ID and return matching product or 404"""
    product = next((p for p in HARDCODED_PRODUCTS if p["id"] == product_id), None)

    if product is None:
        return jsonify({"error": f"Product with ID {product_id} not found"}), 404
    return jsonify(product), 200


@user_bp.route("/register", methods=["POST"])
def register_user():
    """Create a new user in PostgreSQL from JSON input"""
    data = request.get_json() or {}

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
    db.session.add(new_user)
    db.session.commit()

    return jsonify(new_user.to_dict()), 201


@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Retrieve a single user by ID, or return 404 if not found"""
    user = db.session.get(User, user_id)

    if user is None:
        return jsonify({"error": f"User with ID {user_id} not found"}), 404

    return jsonify(user.to_dict()), 200