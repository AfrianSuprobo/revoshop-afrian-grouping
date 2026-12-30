from extensions import db                                                           # Import the SQLAlchemy instance from extensions.py

class Product(db.Model):                                                            # Product model representing products in the database
    __tablename__ = "products"                                                      # Name of the table in the database for the Product model

    id = db.Column(db.Integer, primary_key=True)                                    # Primary key for the product
    category_id = db.Column(                                                        # Foreign key referencing the category of the product
        db.Integer,                                                                 # Data type for the category_id column
        db.ForeignKey("categories.id", onupdate="CASCADE", ondelete="RESTRICT"),    # Foreign key constraint for the category_id column
        nullable=False,                                                             # The category_id column cannot be null
    ) 
    product_name = db.Column(db.String(150), nullable=False)                        # Name of the product
    description = db.Column(db.Text, nullable=True)                                 # Description of the product
    price = db.Column(db.Numeric(10, 2), nullable=False)                            # Price of the product
    stock_quantity = db.Column(db.Integer, nullable=False)                          # Quantity of the product in stock
    created_at = db.Column(                                                         # Date and time when the product was created
        db.DateTime(timezone=True),                                                 # Data type for the created_at column
        server_default=db.func.now(),                                               # Default value for the created_at column is the current time
        nullable=False,                                                             # The created_at column cannot be null
    ) 

    category = db.relationship("Category", back_populates="products")               # Relationship to the Category model, back_populates ensures bidirectional relationship
    order_items_assoc = db.relationship(
        "OrderItem",
        back_populates="product",
        lazy=True,
    )
    orders = db.relationship(                                                       # Relationship to the Order model through the order_items association table
        "Order",                                                                    # Target model for the relationship
        secondary="order_items",                                                      # Association table for the many-to-many relationship between orders and products
        back_populates="products",                                                  # Back-populates the products attribute on the Order model to maintain bidirectional relationship
        viewonly=True,
        lazy=True,                                                                   # Load related orders lazily
    ) 

    def to_dict(self):                                                              # Convert the product instance to a dictionary
        return {                                                                    # Dictionary representation of the product instance
            "id": self.id,                                                          # ID of the product
            "category_id": self.category_id,                                        # ID of the category the product belongs to
            "product_name": self.product_name,                                      # Name of the product
            "description": self.description,                                        # Description of the product
            "price": float(self.price) if self.price is not None else None,         # Price of the product
            "stock_quantity": self.stock_quantity,                                  # Quantity of the product in stock
            "created_at": self.created_at.isoformat() if self.created_at else None, # Date and time when the product was created
        }