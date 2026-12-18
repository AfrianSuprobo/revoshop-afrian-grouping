from flask import Blueprint, jsonify, request                                                       # Import necessary Flask modules for routing and handling requests
from sqlalchemy.exc import IntegrityError, SQLAlchemyError                                          # Import SQLAlchemy exceptions for error handling
from extensions import db                                                                           # Import the database instance from extensions
from models import order                                                                            # Import the order model
from models.category import Category                                                                # Import the category model
from models.product import Product                                                                  # Import the product model

product_bp = Blueprint("products", __name__, url_prefix="/products")                                # Blueprint for product-related routes

def _is_valid_number(value):                                                                        # Check if the value is a valid number (int or float, not bool)
    return isinstance(value, (int, float)) and not isinstance(value, bool)                          # Return True if value is a valid number (int or float, not bool)

def _is_valid_int(value):                                                                           # Check if the value is a valid integer (not bool)
    return isinstance(value, int) and not isinstance(value, bool)                                   # Return True if value is a valid integer (not bool)

@product_bp.route("", methods=["GET"])                                                              # Route to get all products
def get_products():                                                                                 # Get all products ordered by ID
    """Return all products ordered by id from PostgreSQL."""
    products = Product.query.order_by(Product.id).all()                                             # Fetch all products ordered by ID
    return jsonify([p.to_dict() for p in products]), 200                                            # Return the list of products as JSON with HTTP status 200


@product_bp.route("/<int:product_id>", methods=["GET"])                                             # Route to get a single product by its ID
def get_product_by_id(product_id):                                                                  # Get a single product by its ID
    """Return a single product by ID or 404 if not found."""
    product = db.session.get(Product, product_id)                                                   # Fetch the product by its ID from the database
    if product is None:                                                                             # Return 404 if the product is not found
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    return jsonify(product.to_dict()), 200                                                          # Return the product as JSON with HTTP status 200

@product_bp.route("", methods=["POST"])                                                             # Route to create a new product
def create_product():                                                                               # Create a new product
    """Validate input and create a new product in PostgreSQL."""
    data = request.get_json(silent=True)                                                            # Parse the JSON request body
    if not isinstance(data, dict) or not data:                                                      # Check if the request body is a non-empty JSON object
        return jsonify({"error": "JSON request body is required"}), 400

    required_fields = ["product_name", "category_id", "price", "stock_quantity", "description"]     # List of fields required to create a new product
    missing = [field for field in required_fields if field not in data or data[field] is None]      # Identify any required fields that are missing or None
    if missing:                                                                                     # Return 400 if any required fields are missing
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    product_name = data.get("product_name")                                                         # Extract product_name from the request data
    category_id = data.get("category_id")                                                           # Extract category_id from the request data
    price = data.get("price")                                                                       # Extract price from the request data
    stock_quantity = data.get("stock_quantity")                                                     # Extract stock_quantity from the request data
    description = data.get("description")                                                           # Extract description from the request data

    if not isinstance(product_name, str) or not product_name.strip():                               # Validate that product_name is a non-empty string
        return jsonify({"error": "product_name must be a non-empty string"}), 400
    
    if description is not None and not isinstance(description, str):                                # Validate that description is a string if provided
        return jsonify({"error": "description must be a string"}), 400
    
    if not _is_valid_number(price) or price < 0:                                                    # Validate that price is a number >= 0     
        return jsonify({"error": "price must be a number >= 0"}), 400

    if not _is_valid_int(stock_quantity) or stock_quantity < 0:                                     # Validate that stock_quantity is an integer >= 0
        return jsonify({"error": "stock_quantity must be an integer >= 0"}), 400

    if not _is_valid_int(category_id):                                                              # Validate that category_id is an integer
        return jsonify({"error": "category_id must be an integer"}), 400

    category = db.session.get(Category, category_id)                                                # Fetch the category from the database by its ID
    if category is None:                                                                            # Return an error if the category does not exist
        return jsonify({"error": f"Category with id {category_id} not found"}), 400

    new_product = Product(                                                                          # Create a new product instance with the validated fields
        product_name=product_name.strip(),                                                          # Strip any leading/trailing whitespace from the product name
        description=description.strip() if isinstance(description, str) else None,                  # Strip any leading/trailing whitespace from the description if it's a string
        category_id=category_id,                                                                    # Assign the validated category ID to the product
        price=price,                                                                                # Assign the validated price to the product
        stock_quantity=stock_quantity,                                                              # Assign the validated stock quantity to the product
    )

    try:                                                                                            # Attempt to add and commit the new product to the database
        db.session.add(new_product)                                                                 # Add the new product to the session
        db.session.commit()                                                                         # Commit the transaction to save the new product in the database
    except SQLAlchemyError:                                                                         # Rollback the transaction and return an error if a database error occurs                                   
        db.session.rollback()                                                                       # Rollback the transaction to undo any changes made during this session
        return jsonify({"error": "Failed to create product"}), 500                                  # Return an error response indicating the product creation failed
    
    return jsonify(new_product.to_dict()), 201                                                      # Return the created product with a 201 Created status

@product_bp.route("/<int:product_id>", methods=["PUT"])                                             # Route to update an existing product by its ID
def update_product(product_id):                                                                     # Update an existing product by its ID
    """Update an existing product after fetching and validating provided fields."""
    product = db.session.get(Product, product_id)                                                   # Fetch the product from the database by its ID
    if product is None:                                                                             # Return a 404 error if the product with the given ID does not exist
        return jsonify({"error": f"Product with id {product_id} not found"}), 404

    data = request.get_json(silent=True)                                                            # Parse the incoming JSON request body silently, returning None if parsing fails
    if not isinstance(data, dict) or not data:                                                      # Validate that the request body is a non-empty JSON object
        return jsonify({"error": "Request body must be an non-empty JSON object"}), 400

    if "product_name" in data:                                                                      # Check if the product_name field is present in the request data
        product_name = data["product_name"]                                                         # Extract the product_name from the request data
        if not isinstance(product_name, str) or not product_name.strip():                           # Validate that product_name is a non-empty string
            return jsonify({"error": "product_name must be a non-empty string"}), 400               # Return an error if product_name is invalid
        product.product_name = product_name.strip()                                                 # Update the product_name field of the product object

    if "description" in data:                                                                       # Check if the description field is present in the request data
        description = data["description"]                                                           # Extract the description from the request data
        if description is not None and not isinstance(description, str):                            # Validate that description is a string or None
            return jsonify({"error": "description must be a string or null"}), 400                  # Return an error if description is invalid
        product.description = description.strip() if isinstance(description, str) else None         # Update the description field of the product object

    if "price" in data:                                                                             # Check if the price field is present in the request data
        price = data["price"]                                                                       # Extract the price from the request data
        if not _is_valid_number(price) or price < 0:                                                # Validate that price is a number >= 0
            return jsonify({"error": "price must be a number >= 0"}), 400                           # Return an error if price is invalid
        product.price = price                                                                       # Update the price field of the product object

    if "stock_quantity" in data:                                                                    # Check if the stock_quantity field is present in the request data
        stock_quantity = data["stock_quantity"]                                                     # Extract the stock_quantity from the request data
        if not _is_valid_int(stock_quantity) or stock_quantity < 0:                                 # Validate that stock_quantity is an integer >= 0
            return jsonify({"error": "stock_quantity must be an integer >= 0"}), 400                # Return an error if stock_quantity is invalid
        product.stock_quantity = stock_quantity                                                     # Update the stock_quantity field of the product object

    if "category_id" in data:                                                                       # Check if the category_id field is present in the request data
        category_id = data["category_id"]                                                           # Extract the category_id from the request data
        if not _is_valid_int(category_id):                                                          # Validate that category_id is a valid integer
            return jsonify({"error": "category_id must be a valid integer"}), 400                   # Return an error if category_id is invalid
        category = db.session.get(Category, category_id)                                            # Retrieve the category from the database
        if category is None:                                                                        # Check if the category exists
            return jsonify({"error": f"Category with id {category_id} not found"}), 404             # Return an error if the category is not found
        product.category_id = category_id                                                           # Update the category_id field of the product object

    try:                                                                                            # Attempt to commit the updates to the database                                                                                                    
        db.session.commit()                                                                         # Commit the updates to the database
    except SQLAlchemyError:                                                                         # Handle any database errors that occur during the commit
        db.session.rollback()                                                                       # Rollback the transaction in case of an error
        return jsonify({"error": "Failed to update product"}), 500                                  # Return an error response if the update fails

    return jsonify(product.to_dict()), 200                                                          # Return the updated product as a JSON response with status code 200

@product_bp.route("/<int:product_id>", methods=["DELETE"])                                          # Route for deleting a product by its ID
def delete_product(product_id):
    """Delete an existing product by its ID (blocked if active orders exist).""" 
    product = db.session.get(Product, product_id)                                                   # Retrieve the product from the database by its ID
    if product is None:                                                                             # Check if the product exists in the database
        return jsonify({"error": f"Product with id {product_id} not found"}), 404                   # Return an error if the product is not found

    has_active_orders = any(order.status != "cancelled" for order in product.orders)                # Check if the product has any active orders
    if has_active_orders:                                                                           # If the product has active orders, block deletion
        return jsonify({"error": "Cannot delete product with active orders"}), 409

    try:                                                                                            # Attempt to delete the product from the database
        db.session.delete(product)                                                                  # Delete the product object from the session
        db.session.commit()                                                                         # Commit the deletion to the database
    except IntegrityError:                                                                          # Handle integrity errors (e.g., foreign key constraints)
        db.session.rollback()                                                                       # Rollback the transaction in case of an integrity error
        return jsonify({"error": "Cannot delete product with active orders"}), 409                  # Return an error response if deletion is blocked due to active orders
    except SQLAlchemyError:                                                                         # Handle other database errors
        db.session.rollback()                                                                       # Rollback the transaction in case of an error
        return jsonify({"error": "Failed to delete product"}), 500                                  # Return an error response if the deletion fails

    return jsonify({"message": "Product deleted successfully"}), 200                                # Return a success response if the product is deleted successfully