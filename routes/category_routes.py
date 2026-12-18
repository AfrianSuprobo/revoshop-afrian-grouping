from flask import Blueprint, jsonify, request                                                           # Import necessary modules from Flask for routing, JSON responses, and handling requests
from sqlalchemy.exc import IntegrityError, SQLAlchemyError                                              # Import exceptions for handling database errors
from extensions import db                                                                               # Import the SQLAlchemy instance from extensions.py
from models.category import Category                                                                    # Import the Category model from the models package

category_bp = Blueprint("categories", __name__, url_prefix="/categories")                               # Blueprint for category routes with URL prefix /categories

@category_bp.route("", methods=["GET"])                                                                 # Route to get all categories
def get_categories():                                                                                   # Handle GET requests to retrieve all categories
    """Return all categories ordered by id."""                                                          # Function docstring explaining the purpose of the function
    categories = Category.query.order_by(Category.id).all()                                             # Query all categories ordered by their ID
    return jsonify([c.to_dict() for c in categories]), 200                                              # Return JSON response with all categories and HTTP status code 200

@category_bp.route("/<int:category_id>", methods=["GET"])                                               # Route to get a single category by its ID
def get_category_by_id(category_id):                                                                    # Handle GET requests to retrieve a category by ID
    """Return a single category along with its products, or 404 if not found."""
    category = db.session.get(Category, category_id)                                                    # Retrieve the category by its ID from the database
    if category is None:                                                                                # Return 404 if the category is not found
        return jsonify({"error": f"Category with id {category_id} not found"}), 404             

    return jsonify(category.to_dict(include_products=True)), 200                                        # Return JSON response with category details and its products

@category_bp.route("", methods=["POST"])                                                                # Route to create a new category
def create_category():                                                                                  # Handle POST requests to create a new category
    """Validate input and create a new category."""                  
    data = request.get_json(silent=True)                                                                # Parse JSON request body
    if not isinstance(data, dict) or not data:                                                          # Check if the request body is a valid JSON dictionary
        return jsonify({"error": "JSON request body is required"}), 400                                 # Return error if JSON body is missing or invalid

    category_name = data.get("category_name")                                                           # Extract category_name from request data
    if not isinstance(category_name, str) or not category_name.strip():                                 # Validate category_name
        return jsonify({"error": "category_name is required and must be a non-empty string"}), 400      # Return error if invalid

    cleaned_name = category_name.strip()                                                                # Remove leading/trailing whitespace from category_name
    if len(cleaned_name) > 100:                                                                         # Check if category_name exceeds 100 characters
        return jsonify({"error": "category_name must be at most 100 characters"}), 400                  # Return error if too long

    if Category.query.filter_by(category_name=cleaned_name).first():                                    # Check if category name already exists
        return jsonify({"error": "Category name already exists"}), 409                                  # Return error if duplicate exists

    new_category = Category(category_name=cleaned_name)                                                 # Create a new Category instance with the cleaned name
    try:                                                                                                # Attempt to add and commit the new category to the database
        db.session.add(new_category)                                                                    # Add the new category to the session
        db.session.commit()                                                                             # Commit the transaction to save the new category
    except IntegrityError:                                                                              # Handle integrity errors, such as duplicate category names                            
        db.session.rollback()                                                                           # Rollback the session to undo any changes made before the error occurred
        return jsonify({"error": "Category with this name already exists"}), 409                        # Return error if integrity constraint is violated
    except SQLAlchemyError:                                                                             # Handle general SQLAlchemy errors
        db.session.rollback()                                                                           # Rollback the session to undo any changes made before the error occurred
        return jsonify({"error": "Failed to create category"}), 500                                     # Return error if a general database error occurs

    return jsonify(new_category.to_dict()), 201                                                         # Return JSON response with the newly created category

@category_bp.route("/<int:category_id>", methods=["PUT"])                                               # Route to update an existing category by its ID
def update_category(category_id):                                                                       # Update an existing category by its ID
    """Update an existing category's name."""   
    category = db.session.get(Category, category_id)                                                    # Retrieve the category by its ID from the database
    if category is None:                                                                                # If the category does not exist, return a 404 error
        return jsonify({"error": f"Category with id {category_id} not found"}), 404                     # Return error if category does not exist
    
    data = request.get_json(silent=True)                                                                # Parse the JSON request body silently, returning None if parsing fails
    if not isinstance(data, dict) or not data:                                                          # Validate that the request body is a non-empty JSON object                        
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400                  # Return error if request body is not a valid JSON object

    category_name = data.get("category_name")                                                           # Extract the category_name from the request data
    if not isinstance(category_name, str) or not category_name.strip():                                 # Validate that category_name is a non-empty string
        return jsonify({"error": "category_name is required and must be a non-empty string"}), 400      # Return error if validation fails

    cleaned_name = category_name.strip()                                                                # Remove leading and trailing whitespace from category_name
    if len(cleaned_name) > 100:                                                                         # Validate that the cleaned category_name does not exceed 100 characters
        return jsonify({"error": "category_name must be at most 100 characters"}), 400                  # Return error if validation fails   

    existing = Category.query.filter_by(category_name=cleaned_name).first()                             # Check if a category with the same name already exists
    if existing and existing.id != category_id:                                                         # If another category with the same name exists, return a conflict error
        return jsonify({"error": "Category name already exists"}), 409                                  # Return conflict error if category name already exists

    category.category_name = cleaned_name                                                               # Update the category's name with the cleaned value
    try:                                                                                                # Attempt to commit the changes to the database
        db.session.commit()                                                                             # Commit the transaction to save changes to the database
    except IntegrityError:                                                                              # Handle database integrity errors (e.g., unique constraint violations)
        db.session.rollback()                                                                           # Rollback the transaction to maintain database integrity
        return jsonify({"error": "Category with this name already exists"}), 409                        # Return conflict error if category name already exists               
    except SQLAlchemyError:                                                                             # Handle general SQLAlchemy errors
        db.session.rollback()                                                                           # Rollback the transaction to maintain database integrity
        return jsonify({"error": "Failed to update category"}), 500                                     # Return internal server error if update fails

    return jsonify(category.to_dict()), 200                                                             # Return the updated category as JSON with a 200 OK status code

@category_bp.route("/<int:category_id>", methods=["DELETE"])                                            # Route to delete a category by its ID     
def delete_category(category_id):                                                                       # Delete a category by its ID, ensuring no products are associated with it
    """Delete an existing category (blocked if products still belong to it)."""
    category = db.session.get(Category, category_id)                                                    # Retrieve the category by its ID from the database
    if category is None:                                                                                # If the category does not exist, return a 404 error
        return jsonify({"error": f"Category with id {category_id} not found"}), 404

    if category.products:                                                                               # If the category has associated products, block deletion
        return jsonify({"error": "Cannot delete category with existing products"}), 409

    try:                                                                                                # Attempt to delete the category from the database
        db.session.delete(category)                                                                     # Delete the category
        db.session.commit()                                                                             # Commit the transaction to save changes
    except IntegrityError:                                                                              # Handle database integrity errors (e.g., foreign key constraints)
        db.session.rollback()                                                                           # Rollback the transaction to maintain database integrity
        return jsonify({"error": "Cannot delete category with existing products"}), 409                 # Return conflict error if category has associated products
    except SQLAlchemyError:                                                                             # Handle general SQLAlchemy errors
        db.session.rollback()                                                                           # Rollback the transaction to maintain database integrity
        return jsonify({"error": "Failed to delete category"}), 500                                     # Return internal server error if deletion fails

    return jsonify({"message": "Category deleted successfully"}), 200                                   # Return success message with 200 OK status code