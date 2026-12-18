from flask import Blueprint, jsonify, request                                                               # Import necessary modules from Flask for routing, JSON responses, and handling requests
from werkzeug.security import check_password_hash                                                           # Import function to verify hashed passwords
from models.user import User                                                                                # Import the User model from the models package

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")                                                   # Blueprint for authentication routes, with URL prefix /auth

@auth_bp.route("/login", methods=["POST"])                                                                  # Route for user login, accepts POST requests with email and password
def login():                                                                                                # Handle user login requests
    """Authenticate a User by email and password."""                                                        # Function to handle user login requests
    data = request.get_json(silent=True)                                                                    # Parse JSON request body
    if not isinstance(data, dict) or not data:                                                              # Check if the request body is a valid JSON dictionary
        return jsonify({"error": "JSON request body is required"}), 400                                     # Return error if JSON body is missing or invalid

    email = data.get("email")                                                                               # Extract email from request data
    password = data.get("password")                                                                         # Extract password from request data

    if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:    # Validate email and password
        return jsonify({"error": "email and password are required"}), 400                                   # Return error if email or password is missing or invalid

    user = User.query.filter_by(email=email.strip()).first()                                                # Query the user by email
    
    if not user or not check_password_hash(user.password_hash, password):                                   # Check if user exists and password is correct
        return jsonify({"error": "Invalid email or password"}), 401                                         # Return error if user not found or password is incorrect

    return jsonify({                                                                                        # Return JSON response for successful login
        "message": "Login successful",                                                                      # Return success message
        "user": user.to_dict()                                                                              # Include user details in the response
    }), 200                                                                                                 # Return HTTP status code 200 for successful login