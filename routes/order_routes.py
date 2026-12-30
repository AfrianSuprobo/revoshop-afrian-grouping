from decimal import Decimal                                                                                 # Import Decimal for precise monetary calculations
from flask import Blueprint, jsonify, request                                                                # Import Flask utilities for routing and JSON handling
from sqlalchemy.exc import SQLAlchemyError                                                                  # Import SQLAlchemyError for handling database exceptions
from extensions import db                                                                                   # Import the SQLAlchemy instance from extensions.py
from models.associations import OrderItem
from models.order import Order                                                                              # Import the Order model from the models package
from models.product import Product                                                                          # Import the Product model from the models package
from models.user import User                                                                                # Import the User model from the models package

order_bp = Blueprint("order", __name__, url_prefix="/orders")                                               # Blueprint for order-related routes

ALLOWED_STATUSES = {                                                                                        # Set of allowed order statuses
    "pending",
    "paid",
    "processing",
    "shipped",
    "delivered",
    "cancelled"
}

def _is_valid_int(value):                                                                                   # Check if a value is a valid integer (excluding booleans)
    return isinstance(value, int) and not isinstance(value, bool)                                           # Return True if value is an integer and not a boolean, else False

def _parse_order_items_input(data):
    """
    Normalize input into {product_id: total_quantity}.
    Support:
        - {"items": [{"product_id": 1, }]}
        - {"product_ids": [1, 2]} (quantity defaults to 1 per entry)
        """
    quantities_by_product = {}

    if "items" in data and data["items"] is not None:
        items = data["items"]
        if not isinstance(items, list) or not items:
            return None, "items must be a non-empty list"

        for item in items:
            if not isinstance(item, dict):
                return None, "Each item must be an object with product_id and quantity"
            pid = item.get("product_id")
            qty = item.get("quantity", 1)
            if not _is_valid_int(pid) or pid <= 0:
                return None, "product_id must be a positive integer"
            if not _is_valid_int(qty) or qty <= 0:
                return None, "quantity must be a positive integer"
            quantities_by_product[pid] = quantities_by_product.get(pid, 0) + qty

        return quantities_by_product, None

    product_ids = data.get("product_ids")
    if not isinstance(product_ids, list) or not product_ids:
        return None, "items or product_ids must be a non-empty list"

    for pid in product_ids:
        if not _is_valid_int(pid) or pid <= 0:
            return None, "Each product_id must be a positive integer"
        quantities_by_product[pid] = quantities_by_product.get(pid, 0) + 1
    
    return quantities_by_product, None

def _build_order_items_and_deduct_stock(quantities_by_product):
    """Validate products & stock, deduct stock_quantity, and return (OrderItem list, total_amount, error)."""
    product_ids = list(quantities_by_product.keys())
    products = Product.query.filter(Product.id.in_(product_ids)).all()
    products_by_id = {p.id: p for p in products}

    missing_ids = [pid for pid in product_ids if pid not in products_by_id]
    if missing_ids:
        return None, None, f"Products not found: {missing_ids}"

    # Check stock for every item before modifying any row
    for pid, qty in quantities_by_product.items():
        product = products_by_id[pid]
        if product.stock_quantity < qty:
            return (
                None,
                None,
                f"Insufficient stock for '{product.product_name}': requested {qty}, available {product.stock_quantity}",
            )

    order_items = []
    total_amount = Decimal("0.00")

    for pid, qty in quantities_by_product.items():
        product = products_by_id[pid]
        unit_price = Decimal(str(product.price))
        product.stock_quantity -= qty
        total_amount += unit_price * qty
        order_items.append(
            OrderItem(
                product=product,
                quantity=qty,
                unit_price=unit_price,
            )
        )

    return order_items, total_amount, None
        
def _restore_order_stock(order):
    """Restore stock quantities for all items in an order."""
    for item in order.items:
        if item.product is not None:
            item.product.stock_quantity += item.quantity

@order_bp.route("", methods=["GET"])                                                                        # Route to get all orders, optionally filtered by user_id
def get_orders():                                                                                           # Get all orders, optionally filtered by user_id
    """Return all ordersfor the requireduser_id query parameter."""
    user_id = request.args.get("user_id")                                                                   # Get the user_id query parameter if provided
    if user_id is None or not user_id.strip():
        return jsonify({"error": "user_id query parameter is required"}), 400

    try:
        parsed_user_id = int(user_id)
    except ValueError:
        return jsonify({"error": "user_id query parameter must be an integer"}), 400

    if parsed_user_id <=0:
        return jsonify({"error": "user_id query parameter must be a positive integer"}), 400

    orders = Order.query.filter_by(user_id=parsed_user_id).order_by(Order.id).all()
    return jsonify([o.to_dict(include_items=True) for o in orders]), 200

@order_bp.route("/<int:order_id>", methods=["GET"])                                                         # Route to get a single order by its ID                  
def get_order(order_id):                                                                                    # Get a single order by its ID
    """Return a single order with its order items and product details.""" 
    order = db.session.get(Order, order_id)                                                                 # Fetch the order by its ID from the database
    if order is None:                                                                                       # Return an error if the order with the given ID does not exist
        return jsonify({"error": f"Order with id {order_id} not found"}), 404
    
    return jsonify(order.to_dict(include_items=True)), 200                                                  # Return the order with its items and product details

@order_bp.route("", methods=["POST"])                                                                       # Route to create a new order
def create_order():                                                                                         # Create a new order for a user with specified products
    """Place a new order linked to a user, validate stock, and deduct quantities."""
    data = request.get_json(silent=True)                                                                    # Parse the JSON request body silently, returning None if parsing fails
    if not isinstance(data, dict) or not data:                                                              # Validate that the request body is a non-empty JSON object
        return jsonify({"error": "JSON request body is required"}), 400

    user_id = data.get("user_id")                                                                           # Extract the user_id from the request data
    if not _is_valid_int(user_id):                                                                          # Validate that user_id is a valid integer
        return jsonify({"error": "user_id is required and must be an integer"}), 400

    user = db.session.get(User, user_id)                                                                    # Fetch the user by ID from the database
    if user is None:                                                                                        # Return an error if the user does not exist
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    quantities_by_product, parse_err = _parse_order_items_input(data)
    if parse_err:
        return jsonify({"error": parse_err}), 400

    status = data.get("status", "pending")                                                                  # Get the status from the request data, defaulting to "pending" if not provided
    if not isinstance(status, str) or status not in ALLOWED_STATUSES:                                       # Validate that the status is a string and is one of the allowed statuses
        return jsonify(
            {"error": f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}"}
        ), 400     # Return a 400 Bad Request if the status is invalid

    order_items, total_amount, stock_err = _build_order_items_and_deduct_stock(
        quantities_by_product
    )
    if stock_err:
        return jsonify({"error": stock_err}), 400

    new_order = Order(
        user_id=user_id,
        status=status,
        total_amount=total_amount
    )
    new_order.items.extend(order_items)

    try:
        db.session.add(new_order)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to create order"}), 500

    return jsonify(new_order.to_dict(include_items=True)), 201

@order_bp.route("/<int:order_id>", methods=["PUT"])                                                         # Route to update an existing order by its ID
def update_order(order_id):                                                                                 # Update an existing order by its ID
    """Update an existing order's status and/or items."""
    order = db.session.get(Order, order_id)                                                                 # Retrieve the order with the specified ID from the database
    if order is None:                                                                                       # Return a 404 Not Found if the order with the specified ID does not exist
        return jsonify({"error": f"Order with id {order_id} not found"}), 404

    data = request.get_json(silent=True)                                                                    # Parse the incoming JSON request body silently, returning None if parsing fails
    if not isinstance(data, dict) or not data:                                                              # Validate that the request body is a non-empty JSON object
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400

    if "status" in data:                                                                                    # Check if the status field is present in the request body
        status = data["status"]                                                                             # Retrieve the status value from the request body
        if not isinstance(status, str) or status not in ALLOWED_STATUSES:                                   # Validate that the status is a string and is one of the allowed statuses
            return jsonify(
                {"error": f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}"}
            ), 400                                                                                          # Return a 400 Bad Request if the status is invalid
        if status == "cancelled" and order.status != "cancelled":                                                   # If the new status is "cancelled" and the order is not already cancelled
            _restore_order_stock(order)
        order.status = status                                                                               # Update the order's status with the new value
    if "items" in data or "product_ids" in data:
        quantities_by_product, parse_err = _parse_order_items_input(data)
        if parse_err:
            return jsonify({"error": parse_err}), 400

        # Restore old stock before validating/deducting new items
        _restore_order_stock(order)
        order_items, total_amount, stock_err = _build_order_items_and_deduct_stock(
            quantities_by_product
        )
        if stock_err:
            db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
            return jsonify({"error": stock_err}), 400
        
        order.items.clear()
        db.session.flush()
        order.items.extend(order_items)
        order.total_amount = total_amount

    try:
        db.session.commit()                                                                                 # Commit the transaction to save the changes to the database
    except SQLAlchemyError:                                                                                 # Handle any database errors that occur during the commit
        db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
        return jsonify({"error": "Failed to update order"}), 500
    
    return jsonify(order.to_dict(include_items=True)), 200

@order_bp.route("/<int:order_id>", methods=["DELETE"])                                                      # Route to delete an existing order by its ID
def delete_order(order_id):                                                                                 # Define the route handler function for deleting an order
    """Delete an existing order by ID and restore stock if not already canceled."""                                                                  
    order = db.session.get(Order, order_id)                                                                 # Retrieve the order from the database by its ID
    if order is None:                                                                                       # Check if the order exists in the database
        return jsonify({"error": f"Order with id {order_id} not found"}), 404

    try:                                                                                                    # Attempt to delete the order from the database
        if order.status != "cancelled":
            _restore_order_stock(order)                                          # Clear the associated products from the order
        db.session.delete(order)                                                                            # Delete the order from the session
        db.session.commit()                                                                                 # Commit the transaction to save the changes to the database
    except SQLAlchemyError:                                                                                 # Handle any database errors that occur during the commit
        db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
        return jsonify({"error": "Failed to delete order"}), 500                                            # Return a 500 Internal Server Error if the deletion fails

    return jsonify({"message": "Order deleted successfully"}), 200                                          # Return a 200 OK status indicating successful deletion