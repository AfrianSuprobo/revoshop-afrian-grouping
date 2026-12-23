from decimal import Decimal                                                                                 # Import Decimal for precise monetary calculations
from flask import Blueprint, request, jsonify                                                               # Import Flask utilities for routing and JSON handling
from sqlalchemy.exc import SQLAlchemyError                                                                  # Import SQLAlchemyError for handling database exceptions
from extensions import db                                                                                   # Import the SQLAlchemy instance from extensions.py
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

def _resolve_products_and_total(product_ids):                                                               # Helper to fetch unique products and compute total amount
    """Fetch unique products for product_ids and compute total_amount."""       
    if not isinstance(product_ids, list) or not product_ids:                                                # Ensure product_ids is a non-empty list
        return None, None, "product_ids must be a non-empty list of product IDs"                            # Return error if product_ids is not a valid non-empty list

    unique_ids = []                                                                                         # List to store unique product IDs                                                      
    for pid in product_ids:                                                                                 # Iterate over each product ID in the list                                        
        if not _is_valid_int(pid) or pid <= 0:                                                              # Check if the product ID is a valid positive integer
            return None, None, "Each product_id must be a positive integer"                                 # Return error if the product ID is invalid
        if pid not in unique_ids:                                                                           # Add the product ID to the list if it's not already present
            unique_ids.append(pid)                                                                          # Append the valid product ID to the unique_ids list

    products = Product.query.filter(Product.id.in_(unique_ids)).all()                                       # Fetch products matching the unique IDs
    if len(products) != len(unique_ids):                                                                    # Check if all unique product IDs were found
        found_ids = {p.id for p in products}                                                                # Set of found product IDs                                   
        missing_ids = [pid for pid in unique_ids if pid not in found_ids]                                   # List of missing product IDs
        return None, None, f"Products not found: {missing_ids}"                                             # Return error if any product IDs are missing

    total = sum((Decimal(str(p.price)) for p in products), Decimal("0.00"))                                 # Compute the total amount for the products
    return products, total, None                                                                            # Return the products, total amount, and no error

@order_bp.route("", methods=["GET"])                                                                        # Route to get all orders, optionally filtered by user_id
def get_orders():                                                                                           # Get all orders, optionally filtered by user_id
    """Return all orders, optionally filtered by user_id query parameter."""
    user_id = request.args.get("user_id")                                                                   # Get the user_id query parameter if provided
    query = Order.query.order_by(Order.id)                                                                  # Initialize the query to fetch orders ordered by ID

    if user_id is not None:                                                                                 # If a user_id is provided, filter the orders by this user ID
        try:                                                                                                # Attempt to parse the user_id as an integer
            parsed_user_id = int(user_id)                                                                   # Parse the user_id as an integer
        except ValueError:                                                                                  # Catch the case where user_id is not a valid integer
            return jsonify({"error": "user_id query parameter must be an integer"}), 400                    # Return error if user_id is not an integer
        query = query.filter_by(user_id=parsed_user_id)                                                     # Filter the query by the parsed user ID                                      

    orders = query.all()                                                                                    # Execute the query to fetch all matching orders                       
    return jsonify([o.to_dict(include_items=True) for o in orders]), 200                                    # Return the list of orders with their items and product details

@order_bp.route("/<int:order_id>", methods=["GET"])                                                         # Route to get a single order by its ID                  
def get_order(order_id):                                                                                    # Get a single order by its ID
    """Return a single order with its order items and product details.""" 
    order = db.session.get(Order, order_id)                                                                 # Fetch the order by its ID from the database
    if order is None:                                                                                       # Return an error if the order with the given ID does not exist
        return jsonify({"error": f"Order with id {order_id} not found"}), 404
    
    return jsonify(order.to_dict(include_items=True)), 200                                                  # Return the order with its items and product details

@order_bp.route("", methods=["POST"])                                                                       # Route to create a new order
def create_order():                                                                                         # Create a new order for a user with specified products
    """Place a new order linked to a user and one or more products."""
    data = request.get_json(silent=True)                                                                    # Parse the JSON request body silently, returning None if parsing fails
    if not isinstance(data, dict) or not data:                                                              # Validate that the request body is a non-empty JSON object
        return jsonify({"error": "JSON request body is required"}), 400

    user_id = data.get("user_id")                                                                           # Extract the user_id from the request data
    if not _is_valid_int(user_id):                                                                          # Validate that user_id is a valid integer
        return jsonify({"error": "user_id is required and must be an integer"}), 400

    user = db.session.get(User, user_id)                                                                    # Fetch the user by ID from the database
    if user is None:                                                                                        # Return an error if the user does not exist
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    # Support either {"product_ids": [1, 2, 3]} or {"items": [{"product_id": 1}, ...]}
    product_ids = data.get("product_ids")                                                                   # Extract the list of product IDs from the request data
    if product_ids is None and isinstance(data.get("items"), list):                                         # If product_ids is not provided, extract it from the "items" list
        product_ids = [                                                                                     # Extract product IDs from the "items" list
            item.get("product_id")                                                                          # Extract the product_id from each item in the "items" list
            for item in data["items"]                                                                       # Iterate over each item in the "items" list
            if isinstance(item, dict)                                                                       # Only include items that are dictionaries
        ]

    products, total_amount, err = _resolve_products_and_total(product_ids)                                  # Resolve the product objects and calculate the total amount
    if err:                                                                                                 # Return an error if there was an issue resolving the products or calculating the total amount
        return jsonify({"error": err}), 400                                                                 # Return a 400 Bad Request with the error message

    status = data.get("status", "pending")                                                                  # Get the status from the request data, defaulting to "pending" if not provided
    if not isinstance(status, str) or status not in ALLOWED_STATUSES:                                       # Validate that the status is a string and is one of the allowed statuses
        return jsonify({"error": f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}"}), 400     # Return a 400 Bad Request if the status is invalid

    new_order = Order(                                                                                      # Create a new Order object with the provided user ID, status, and total amount
        user_id=user_id,                                                                                    # Set the user ID for the new order
        status=status,                                                                                      # Set the status for the new order
        total_amount=total_amount,                                                                          # Set the total amount for the new order
    )
    new_order.products.extend(products)                                                                     # Add the resolved product objects to the new order's products list

    try:                                                                                                    # Attempt to add the new order to the database and commit the transaction
        db.session.add(new_order)                                                                           # Add the new order to the session for committing
        db.session.commit()                                                                                 # Commit the transaction to save the new order in the database
    except SQLAlchemyError:                                                                                 # Handle any database errors that occur during the transaction
        db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
        return jsonify({"error": "Failed to create order"}), 500                                            # Return a 500 Internal Server Error if the order creation fails

    return jsonify(new_order.to_dict(include_items=True)), 201                                              # Return a 201 Created response with the new order's details

@order_bp.route("/<int:order_id>", methods=["PUT"])                                                         # Route to update an existing order by its ID
def update_order(order_id):                                                                                 # Update an existing order by its ID
    """Update an existing order's status and/or products."""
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
        order.status = status                                                                               # Update the order's status with the new value

    if "product_ids" in data:                                                                               # Check if the product_ids field is present in the request body
        products, total_amount, err = _resolve_products_and_total(data["product_ids"])                      # Resolve the product IDs to actual product objects and calculate the total amount
        if err:
            return jsonify({"error": err}), 400                                                             # Return a 400 Bad Request if there is an error resolving the products
        order.products.clear()                                                                              # Clear the existing products from the order
        order.products.extend(products)                                                                     # Add the resolved products to the order
        order.total_amount = total_amount                                                                   # Update the order's total amount with the calculated value

    try:                                                                                                    # Attempt to commit the changes to the database
        db.session.commit()                                                                                 # Commit the transaction to save the changes to the database
    except SQLAlchemyError:                                                                                 # Handle any database errors that occur during the commit
        db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
        return jsonify({"error": "Failed to update order"}), 500                                            # Return a 500 Internal Server Error if the update fails

    return jsonify(order.to_dict(include_items=True)), 200                                                  # Return the updated order with a 200 OK status

@order_bp.route("/<int:order_id>", methods=["DELETE"])                                                      # Route to delete an existing order by its ID
def delete_order(order_id):                                                                                 # Define the route handler function for deleting an order
    """Delete an existing order by ID."""                                                                  
    order = db.session.get(Order, order_id)                                                                 # Retrieve the order from the database by its ID
    if order is None:                                                                                       # Check if the order exists in the database
        return jsonify({"error": f"Order with id {order_id} not found"}), 404

    try:                                                                                                    # Attempt to delete the order from the database
        order.products.clear()                                                                              # Clear the associated products from the order
        db.session.delete(order)                                                                            # Delete the order from the session
        db.session.commit()                                                                                 # Commit the transaction to save the changes to the database
    except SQLAlchemyError:                                                                                 # Handle any database errors that occur during the commit
        db.session.rollback()                                                                               # Roll back the transaction to undo any changes made before the error occurred
        return jsonify({"error": "Failed to delete order"}), 500                                            # Return a 500 Internal Server Error if the deletion fails

    return jsonify({"message": "Order deleted successfully"}), 200                                          # Return a 200 OK status indicating successful deletion