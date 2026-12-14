from flask import Blueprint, jsonify

product_bp = Blueprint("products", __name__, url_prefix="/products")

# Warm-up hardcoded product data (list of dicts with consistent keys)
HARDCODED_PRODUCTS = [
    {"id": 1, "name": "iPhone 18 Pro Max Burgundy 2TB", "price": 1499.99, "stock": 20},
    {"id": 2, "name": "Samsung Galaxy Z Fold8", "price": 1299.99, "stock": 15},
    {"id": 3, "name": "iPad Pro M6 1TB", "price": 899.99, "stock": 10},
    {"id": 4, "name": "Nike Running Shoes", "price": 120.00, "stock": 50},
]


@product_bp.route(" ", methods=["GET"])
def get_products():
    """Return all hardcoded products as JSON."""
    return jsonify(HARDCODED_PRODUCTS), 200


@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product_by_id(product_id):
    """Filter hardcoded products by ID and return matching product or 404."""
    product = next((p for p in HARDCODED_PRODUCTS if p["id"] == product_id), None)

    if product is None:
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    return jsonify(product), 200