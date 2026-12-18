import pytest                                                   # Import the pytest library for writing and running tests
from app import create_app                                      # Import the create_app function from the app module
from extensions import db                                       # Import the database instance from the extensions module
from models import Category, Product                            # Import the Category and Product models from the models module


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


@pytest.fixture                                                 # Fixture for creating a sample category in the database
def sample_category(app):                                       # Create and return a sample category in the database
    category = Category(category_name="Home Appliances")        # Create a new Category instance with the name "Home Appliances"
    db.session.add(category)                                    # Add the category to the current database session
    db.session.commit()                                         # Commit the current database session to save the category
    return category


@pytest.fixture                                                 # Fixture for creating a sample category with an associated product in the database
def sample_category_with_product(app, sample_category):         # Create and return a sample category with an associated product in the database
    product = Product(                                          # Create a new Product instance associated with the sample category
        category_id=sample_category.id,                         # Associate the product with the sample category
        product_name="Air Fryer",                               # Set the product name to "Air Fryer"
        description="Digital air fryer",                        # Set the product description
        price=89.99,                                            # Set the product price
        stock_quantity=25,                                      # Set the product stock quantity
    )
    db.session.add(product)                                     # Add the product to the current database session
    db.session.commit()                                         # Commit the current database session to save the product
    return sample_category                                      # Return the sample category with the associated product