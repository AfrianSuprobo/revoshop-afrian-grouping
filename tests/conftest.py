import pytest
from app import create_app
from extensions import db
from models import Category, Product


@pytest.fixture
def app():
    test_app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        }
    )

    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_category(app):
    category = Category(category_name="Home Appliances")
    db.session.add(category)
    db.session.commit()
    return category


@pytest.fixture
def sample_category_with_product(app, sample_category):
    product = Product(
        category_id=sample_category.id,
        product_name="Air Fryer",
        description="Digital air fryer",
        price=89.99,
        stock_quantity=25,
    )
    db.session.add(product)
    db.session.commit()
    return sample_category