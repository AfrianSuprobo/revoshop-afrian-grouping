from decimal import Decimal
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from extensions import db
from models.order import Order
from models.product import Product
from models.user import User

order_bp = Blueprint("order", __name__, url_prefix="/orders")

ALLOWED_STATUSES = {
    "pending",
    "paid",
    "processing",
    "shipped",
    "delivered",
    "cancelled"
}

def _is_valid_int(value):
    return isinstance(value, int) and not isinstance(value, bool)

def _resolve_products_and_total(product_ids):
    """Fetch unique products for product_ids and compute total_amount."""
    if not isinstance(product_ids, list) or not product_ids:
        return None, None, "product_ids must be a non-empty list of product IDs"

    unique_ids = []
    for pid in product_ids:
        if not _is_valid_int(pid) or pid <= 0:
            return None, None, "Each product_id must be a positive integer"
        if pid not in unique_ids:
            unique_ids.append(pid)

    products = Product.query.filter(Product.id.in_(unique_ids)).all()
    if len(products) != len(unique_ids):
        found_ids = {p.id for p in products}
        missing_ids = [pid for pid in unique_ids if pid not in found_ids]
        return None, None, f"Products not found: {missing_ids}"

    total = sum((Decimal(str(p.price)) for p in products), Decimal("0.00"))
    return products, total, None

@order_bp.route("", methods=["GET"])
def get_orders():
    """Return all orders, optionally filtered by user_id query parameter."""
    user_id = request.args.get("user_id")
    query = Order.query.order_by(Order.id)

    if user_id is not None:
        try:
            parsed_user_id = int(user_id)
        except ValueError:
            return jsonify({"error": "user_id query parametermust be an integer"}), 400
        query = query.filter_by(user_id=parsed_user_id)

    orders = query.all()
    return jsonify([o.to_dict(include_items=True) for o in orders]), 200

@order_bp.route("/<int:order_id>", methods=["GET"])
def get_order(order_id):
    """Return a single order with its order items and product details."""
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order with id {order_id} not found"}), 404
    
    return jsonify(order.to_dict(include_items=True)), 200

@order_bp.route("", methods=["POST"])
def create_order():
    """Place a new order linked to a user and one or more products."""
    data = request.get_json()
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON request body is required"}), 400

    user_id = data.get("user_id")
    if not _is_valid_int(user_id):
        return jsonify({"error": "user_id is required and must be an integer"}), 400

    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    # Support either {"product_ids": [1, 2, 3]} or {"items": [{"product_id": 1}, ...]}
    product_ids = data.get("product_ids")
    if product_ids is None and isinstance(data.get("items"), list):
        product_ids = [
            item.get("product_id")
            for item in data["items"]
            if isinstance(item, dict)
        ]

    products, total_amount, err = _resolve_products_and_total(product_ids)
    if err:
        return jsonify({"error": err}), 400

    status = data.get("status", "pending")
    if not isinstance(status, str) or status not in ALLOWED_STATUSES:
        return jsonify({"error": f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}"}), 400

    new_order = Order(
        user_id=user_id,
        status=status,
        total_amount=total_amount,
    )
    new_order.products.extend(products)

    try:
        db.session.add(new_order)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to create order"}), 500

    return jsonify(new_order.to_dict(include_items=True)), 201

@order_bp.route("/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    """Update an existing order's status and/or products."""
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order with id {order_id} not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400

    if "status" in data:
        status = data["status"]
        if not isinstance(status, str) or status not in ALLOWED_STATUSES:
            return jsonify(
                {"error": f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}"}
            ), 400
        order.status = status

    if "product_ids" in data:
        products, total_amount, err = _resolve_products_and_total(data["product_ids"])
        if err:
            return jsonify({"error": err}), 400
        order.products.clear()
        order.products.extend(products)
        order.total_amount = total_amount

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to update order"}), 500

    return jsonify(order.to_dict(include_items=True)), 200

@order_bp.route("/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    """Delete an existing order by ID."""
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": f"Order with id {order_id} not found"}), 404

    try:
        order.products.clear()
        db.session.delete(order)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to delete order"}), 500

    return jsonify({"message": "Order deleted successfully"}), 200