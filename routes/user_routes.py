from flask import Blueprint, jsonify, request                                           # Import necessary Flask modules for routing and handling requests
from werkzeug.security import generate_password_hash                                    # Import for securely hashing user passwords before storing in the database
from sqlalchemy.exc import SQLAlchemyError                                              # Import for handling SQLAlchemy-specific errors during database operations
from extensions import db                                                               # Import the SQLAlchemy instance for database operations
from models.user import User                                                            # Import the User model representing users in the database

user_bp = Blueprint("users", __name__, url_prefix="/users")                             # Define a Blueprint for user-related routes with the URL prefix "/users"

@user_bp.route("", methods=["POST"])                                                    # Route for creating a new user
@user_bp.route("/register", methods=["POST"])                                           # Route for user registration
def register_user():                                                                    # Handle user registration by creating a new user in the database
    """Create a new User in PostgreSQL from JSON input."""
    data = request.get_json(silent=True)                                                # Parse the incoming JSON request body silently, without raising an error if parsing fails
    if not isinstance(data, dict) or not data:                                          # Ensure the request body is a non-empty JSON object
        return jsonify({"error": "JSON request body is required"}), 400                 # Return a 400 Bad Request if the JSON body is missing or invalid

    username = data.get("username")                                                     # Extract the username from the request data
    email = data.get("email")                                                           # Extract the email from the request data
    password = data.get("password")                                                     # Extract the password from the request data

    if not username or not email or not password:                                       # Ensure all required fields are provided
        return jsonify({"error": "username, email, and password are required"}), 400    # Return a 400 Bad Request if any required field is missing

    if User.query.filter_by(email=email).first():                                       # Check if the email is already registered
        return jsonify({"error": "Email already registered"}), 409                      # Return a 409 Conflict if the email is already in use

    new_user = User(                                                                    # Create a new User instance with the provided data
        username=username,                                                              # Set the username for the new user
        email=email,                                                                    # Set the email for the new user
        password_hash=generate_password_hash(password),                                 # Hash the password before storing it in the database
    )
    try:                                                                                # Attempt to add the new user to the database
        db.session.add(new_user)                                                        # Add the new user to the session before committing
        db.session.commit()                                                             # Commit the session to save the new user in the database
    except SQLAlchemyError:                                                             # Handle any SQLAlchemy-specific errors during the commit
        db.session.rollback()                                                           # Rollback the session in case of an error
        return jsonify({"error": "Failed to create user"}), 500                         # Return a 500 Internal Server Error if user creation fails

    return jsonify(new_user.to_dict()), 201                                             # Return the newly created user with a 201 Created status code


@user_bp.route("/<int:user_id>", methods=["GET"])                                       # Route for retrieving a single user by ID
def get_user(user_id):                                                                  # Handle retrieving a single user by ID
    """Retrieve a single User by ID, or return 404 if not found."""
    user = db.session.get(User, user_id)                                                # Retrieve the user from the database by ID

    if user is None:                                                                    # If the user is not found in the database
        return jsonify({"error": f"User with id {user_id} not found"}), 404             # Return a 404 Not Found error

    return jsonify(user.to_dict()), 200                                                 # Return the user data with a 200 OK status code