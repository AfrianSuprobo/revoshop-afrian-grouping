from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from extensions import db
from models.category import Category

category_bp = Blueprint("categories", __name__, url_prefix="/categories")

@category_bp.route("", methods=["GET"])
def get_categories():
    """Return all categories ordered by id."""
    categories = Category.query.order_by(Category.id).all()
    return jsonify([c.to_dict() for c in categories]), 200

@category_bp.route("/<int:category_id>", methods=["GET"])
def get_category_by_id(category_id):
    """Return a single category along with its products, or 404 if not found."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category with id {category_id} not found"}), 404

    return jsonify(category.to_dict(include_products=True)), 200

@category_bp.route("", methods=["POST"])
def create_category():
    """Validate input and create a new category."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON request body is required"}), 400

    category_name = data.get("category_name")
    if not isinstance(category_name, str) or not category_name.strip():
        return jsonify({"error": "category_name is required and must be a non-empty string"}), 400

    cleaned_name = category_name.strip()
    if len(cleaned_name) > 100:
        return jsonify({"error": "category_name must be at most 100 characters"}), 400

    if Category.query.filter_by(category_name=cleaned_name).first():
        return jsonify({"error": "Category name already exists"}), 409

    new_category = Category(category_name=cleaned_name)
    try:
        db.session.add(new_category)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category with this name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to create category"}), 500

    return jsonify(new_category.to_dict()), 201

@category_bp.route("/<int:category_id>", methods=["PUT"])
def update_category(category_id):
    """Update an existing category's name."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category with id {category_id} not found"}), 404
    
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Request body must be a non-empty JSON object"}), 400

    category_name = data.get("category_name")
    if not isinstance(category_name, str) or not category_name.strip():
        return jsonify({"error": "category_name is required and must be a non-empty string"}), 400

    cleaned_name = category_name.strip()
    if len(cleaned_name) > 100:
        return jsonify({"error": "category_name must be at most 100 characters"}), 400

    existing = Category.query.filter_by(category_name=cleaned_name).first()
    if existing and existing.id != category_id:
        return jsonify({"error": "Category name already exists"}), 409

    category.category_name = cleaned_name
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category with this name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to update category"}), 500

    return jsonify(category.to_dict()), 200

@category_bp.route("/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    """Delete an existing category (blocked if products still belong to it)."""
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": f"Category with id {category_id} not found"}), 404

    if category.products:
        return jsonify({"error": "Cannot delete category with existing products"}), 409

    try:
        db.session.delete(category)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Cannot delete category with existing products"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to delete category"}), 500

    return jsonify({"message": "Category deleted successfully"}), 200