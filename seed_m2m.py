from app import app
from extensions import db
from models import User, Category, Product, Order

with app.app_context():
    # Ensure at least one user exists
    user = User.query.first()
    if not user:
        raise RuntimeError("No user found. Register a user via POST /users/register first.")

    # Create categories
    electronics = Category.query.filter_by(category_name="Electronics").first()
    if not electronics:
        electronics = Category(category_name="Electronics")
        db.session.add(electronics)

    books = Category.query.filter_by(category_name="Books").first()
    if not books:
        books = Category(category_name="Books")
        db.session.add(books)

    db.session.flush()

    # Create products
    iphone = Product.query.filter_by(product_name="iPhone 18 Pro Max Burgundy 2TB").first()
    if not iphone:
        iphone = Product(
            category_id=electronics.id,
            product_name="iPhone 18 Pro Max Burgundy 2TB",
            description="Apple smartphone",
            price=1499.99,
            stock_quantity=20,
        )
        db.session.add(iphone)

    comedy_book = Product.query.filter_by(product_name="Stand Up Comedy Indonesia").first()
    if not comedy_book:
        comedy_book = Product(
            category_id=books.id,
            product_name="Stand Up Comedy Indonesia",
            description="Theoretical stand-up comedy book",
            price=24.99,
            stock_quantity=100,
        )
        db.session.add(comedy_book)

    db.session.flush()

    # Create 1 order and link MULTIPLE products via the many-to-many relationship
    # Guard against duplicate seed: check if this demo order already exists
    existing_order = (
        Order.query
        .filter_by(user_id=user.id, status="pending", total_amount=1524.98)
        .first()
    )
    if existing_order:
        print(f"Seed data already exists — Order #{existing_order.id} with products: {[p.product_name for p in existing_order.products]}")
    else:
        order = Order(
            user_id=user.id,
            status="pending",
            total_amount=1524.98,
        )
        order.products.append(iphone)
        order.products.append(comedy_book)

        db.session.add(order)
        db.session.commit()

        print(f"Created Order #{order.id} with products: {[p.product_name for p in order.products]}")