from app import app                                                                             # Import the Flask app instance
from extensions import db                                                                       # Import the database instance
from models import User, Category, Product, Order                                               # Import the database models

# This script seeds the database with initial data for categories, products, and a demo order with many-to-many product associations
with app.app_context():                                                                         # Activate the Flask application context for database operations
    # Ensure at least one user exists
    user = User.query.first()                                                                   # Get the first user from the database
    if not user:                                                                                # Raise an error if no user exists in the database
        raise RuntimeError("No user found. Register a user via POST /users/register first.")    # Raise an error if no user exists in the database

    # Create categories
    electronics = Category.query.filter_by(category_name="Electronics").first()                 # Get the Electronics category from the database
    if not electronics:                                                                         # If the Electronics category does not exist, create it
        electronics = Category(category_name="Electronics")                                     # Create a new Electronics category if it doesn't exist
        db.session.add(electronics)                                                             # Add the Electronics category to the session

    books = Category.query.filter_by(category_name="Books").first()                             # Get the Books category from the database
    if not books:                                                                               # If the Books category does not exist, create it
        books = Category(category_name="Books")                                                 # Create a new Books category if it doesn't exist
        db.session.add(books)                                                                   # Add the Books category to the session

    db.session.flush()                                                                          # Flush the session to generate IDs for the new categories

    # Create products
    iphone = Product.query.filter_by(product_name="iPhone 18 Pro Max Burgundy 2TB").first()     # Get the iPhone product from the database
    if not iphone:                                                                              # If the iPhone product does not exist, create it
        iphone = Product(                                                                       # Create a new iPhone product if it doesn't exist
            category_id=electronics.id,                                                         # Set the category ID to the Electronics category's ID
            product_name="iPhone 18 Pro Max Burgundy 2TB",                                      # Set the product name
            description="Apple smartphone",                                                     # Set the product description
            price=1499.99,                                                                      # Set the product price
            stock_quantity=20,                                                                  # Set the stock quantity
        )
        db.session.add(iphone)                                                                  # Add the iPhone product to the session

    comedy_book = Product.query.filter_by(product_name="Stand Up Comedy Indonesia").first()     # Get the comedy book product from the database
    if not comedy_book:                                                                         # If the comedy book product does not exist, create it      
        comedy_book = Product(                                                                  # Create a new comedy book product if it doesn't exist
            category_id=books.id,                                                               # Set the category ID to the Books category's ID
            product_name="Stand Up Comedy Indonesia",                                           # Set the product name
            description="Theoretical stand-up comedy book",                                     # Set the product description
            price=24.99,                                                                        # Set the product price
            stock_quantity=100,                                                                 # Set the stock quantity
        )
        db.session.add(comedy_book)                                                             # Add the comedy book product to the session

    db.session.flush()                                                                          # Flush the session to generate IDs for the new products

    # Create 1 order and link MULTIPLE products via the many-to-many relationship
    # Guard against duplicate seed: check if this demo order already exists
    existing_order = (                                                                          # Check if an order with the same user, status, and total amount already exists
        Order.query                                                                             # Query the Order table to check for an existing order with the same user, status, and total amount
        .filter_by(user_id=user.id, status="pending", total_amount=1524.98)                     # Filter the orders by user ID, status, and total amount
        .first()                                                                                # Get the first matching order, if any
    )
    if existing_order:                                                                          # If an existing order is found, print a message and skip creating a new order
        print(f"Seed data already exists — Order #{existing_order.id} with products: {[p.product_name for p in existing_order.products]}") # Print a message indicating that the seed data already exists
    else:                                                                                       # If no existing order is found, create a new order with the specified products
        order = Order(                                                                          # Create a new order instance with the specified user, status, and total amount
            user_id=user.id,                                                                    # Set the user ID for the order
            status="pending",                                                                   # Set the order status to pending
            total_amount=1524.98,                                                               # Set the total amount for the order
        )
        order.products.append(iphone)                                                           # Link the iPhone product to the order
        order.products.append(comedy_book)                                                      # Link the comedy book product to the order

        db.session.add(order)                                                                   # Add the order to the session
        db.session.commit()                                                                     # Commit the session to save the order and its product associations

        print(f"Created Order #{order.id} with products: {[p.product_name for p in order.products]}") # Print a message indicating the created order and its products