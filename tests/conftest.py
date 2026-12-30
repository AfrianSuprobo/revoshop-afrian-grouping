import pytest                                                   # Import the pytest library for writing and running tests
from werkzeug.security import generate_password_hash            # Import the generate_password_hash function from werkzeug.security for password hashing
from app import create_app                                      # Import the create_app function from the app module
from extensions import db                                       # Import the database instance from the extensions module
from models import Category, Order, OrderItem, Product, User               # Import the Category, Order, Product, and User models from the models module


@pytest.fixture                                                 # Fixture for creating the Flask application instance for testing
def app():                                                      # Create and configure the Flask application instance for testing
    test_app = create_app(                                      # Create the Flask application instance with the test configuration
        {
            "TESTING": True,                                    # Enable testing mode for the Flask application
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",    # Use an in-memory SQLite database for testing
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,            # Disable SQLAlchemy event system to save resources during testing
        }
    )

    with test_app.app_context():                                # Push the application context for the test app
        db.create_all()                                         # Create all database tables for the test app
        yield test_app                                          # Yield the test app instance to the test functions
        db.session.remove()                                     # Remove the current database session
        db.drop_all()                                           # Drop all database tables for the test app


@pytest.fixture                                                 # Fixture for creating a test client for the Flask application
def client(app):                                                # Create and return a test client for the Flask application
    return app.test_client()                                    # Return the test client for the Flask application

@pytest.fixture                                                 # Fixture for creating a sample user in the database
def sample_user(app):                                           # Create and return a sample user in the database
    user = User(                                                # Create a new User instance
        username="afrian_test",                                 # Set the username to "afrian_test"
        email="afrian@example.com",                             # Set the email to "afrian@example.com"
        password_hash=generate_password_hash("secret123")       # Hash and set the password
    )
    db.session.add(user)                                        # Add the user to the current database session
    db.session.commit()                                         # Commit the current database session to save the user
    return user

@pytest.fixture                                                 # Fixture for creating a sample product in the database
def second_user(app):                                           # Create and return a second sample user in the database
    user = User(                                                # Create a new User instance
        username="budi_test",                                   # Set the username to "budi_test"
        email="budi@example.com",                               # Set the email to "budi@example.com"
        password_hash=generate_password_hash("secret456")       # Hash and set the password
    )
    db.session.add(user)                                        # Add the user to the current database session
    db.session.commit()                                         # Commit the current database session to save the user
    return user

@pytest.fixture                                                 # Fixture for creating a sample category in the database
def sample_category(app):                                       # Create and return a sample category in the database
    category = Category(category_name="Home Appliances")        # Create a new Category instance with the name "Home Appliances"
    db.session.add(category)                                    # Add the category to the current database session
    db.session.commit()                                         # Commit the current database session to save the category
    return category

@pytest.fixture                                                 # Fixture for creating a second sample user in the database
def sample_product(app, sample_category):                       # Create and return a sample product in the database
    product = Product(                                          # Create a new Product instance associated with the sample category
        category_id=sample_category.id,                         # Associate the product with the sample category
        product_name="Air Fryer",                               # Set the product name to "Air Fryer"
        description="Digital air fryer",                        # Set the product description
        price=89.99,                                            # Set the product price
        stock_quantity=25,                                      # Set the product stock quantity
    )
    db.session.add(product)                                     # Add the product to the current database session
    db.session.commit()                                         # Commit the current database session to save the product
    return product                                              # Return the sample product

@pytest.fixture                                                 # Fixture for creating a sample category with an associated product in the database
def sample_category_with_product(sample_category,
sample_product):                                                # Create and return a sample category with an associated product in the database
    return sample_category

@pytest.fixture                                                 # Fixture for creating a sample product associated with a category
def sample_order(app, sample_user, sample_product):
    order = Order(                                              # Create a new Order instance associated with the sample user and product
        user_id=sample_user.id,                                 # Associate the order with the sample user
        status="pending",                                       # Set the order status to "pending"
        total_amount=sample_product.price,                      # Set the order total amount
    )
    sample_product.stock_quantity -= 1
    order.items.append(
        OrderItem(
            product=sample_product,
            quantity=1,
            unit_price=sample_product.price
        )
    )
    db.session.add(order)                                       # Add the order to the current database session
    db.session.commit()                                         # Commit the current database session to save the order
    return order                                                # Return the sample order