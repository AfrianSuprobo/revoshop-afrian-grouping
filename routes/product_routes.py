from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from extensions import db
from models import order
from models.category import Category
from models.product import Product

product_bp = Blueprint("products", __name__, url_prefix="/products")

def _is_valid_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)

def _is_valid_int(value):
    return isinstance(value, int) and not isinstance(value, bool)

@product_bp.route("", methods=["GET"])
def get_products():
    """Return all products ordered by id from PostgreSQL."""
    products = Product.query.order_by(Product.id).all()
    return jsonify([p.to_dict() for p in products]), 200


@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product_by_id(product_id):
    """Return a single product by ID or 404 if not found."""
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    return jsonify(product.to_dict()), 200

@product_bp.route("", methods=["POST"])
def create_product():
    """Validate input and create a new product in PostgreSQL."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON request body is required"}), 400

    required_fields = ["product_name", "category_id", "price", "stock_quantity", "description"]
    missing = [field for field in required_fields if field not in data or data[field] is None]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    product_name = data.get("product_name")
    category_id = data.get("category_id")
    price = data.get("price")
    stock_quantity = data.get("stock_quantity")
    description = data.get("description")

    if not isinstance(product_name, str) or not product_name.strip():
        return jsonify({"error": "product_name must be a non-empty string"}), 400
    
    if description is not None and not isinstance(description, str):
        return jsonify({"error": "description must be a string"}), 400
    
    if not _is_valid_number(price) or price < 0:
        return jsonify({"error": "price must be a number >= 0"}), 400

    if not _is_valid_int(stock_quantity) or stock_quantity < 0:
        return jsonify({"error": "stock_quantity must be an integer >= 0"}), 400

    if not _is_valid_int(category_id):
        return jsonify({"error": "category_id must be an integer"}), 400

    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category with id {category_id} not found"}), 400

    new_product = Product(
        product_name=product_name.strip(),
        description=description.strip() if isinstance(description, str) else None,
        category_id=category_id,
        price=price,
        stock_quantity=stock_quantity,
    )

    try:
        db.session.add(new_product)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to create product"}), 500
    
    return jsonify(new_product.to_dict()), 201

@product_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    """Update an existing product after fetching and validating provided fields."""
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Request body must be an non-empty JSON object"}), 400

    if "product_name" in data:
        product_name = data["product_name"]
        if not isinstance(product_name, str) or not product_name.strip():
            return jsonify({"error": "product_name must be a non-empty string"}), 400
        product.product_name = product_name.strip()

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return jsonify({"error": "description must be a string or null"}), 400
        product.description = description.strip() if isinstance(description, str) else None

    if "price" in data:
        price = data["price"]
        if not _is_valid_number(price) or price < 0:
            return jsonify({"error": "price must be a number >= 0"}), 400
        product.price = price

    if "stock_quantity" in data:
        stock_quantity = data["stock_quantity"]
        if not _is_valid_int(stock_quantity) or stock_quantity < 0:
            return jsonify({"error": "stock_quantity must be an integer >= 0"}), 400
        product.stock_quantity = stock_quantity

    if "category_id" in data:
        category_id = data["category_id"]
        if not _is_valid_int(category_id):
            return jsonify({"error": "category_id must be a valid integer"}), 400
        category = db.session.get(Category, category_id)
        if category is None:
            return jsonify({"error": f"Category with id {category_id} not found"}), 404
        product.category_id = category_id

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to update product"}), 500

    return jsonify(product.to_dict()), 200

@product_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    """Delete an existing product by its ID (blocked if active orders exist)."""
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    has_active_orders = any(order.status != "cancelled" for order in product.orders)
    if has_active_orders:
        return jsonify({"error": "Cannot delete product with active orders"}), 409

    try:
        db.session.delete(product)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Cannot delete product with active orders"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to delete product"}), 500

    return jsonify({"message": "Product deleted successfully"}), 200