from extensions import db                                                                           # Import the SQLAlchemy instance from extensions.py

class Order(db.Model):                                                                              # Order model representing customer orders in the database
    __tablename__ = "orders"                                                                        # Name of the table in the database for the Order model

    id = db.Column(db.Integer, primary_key=True)                                                    # Primary key for the order
    user_id = db.Column(                                                                            # Foreign key referencing the user who placed the order         
        db.Integer,                                                                                 # Data type for the user_id column
        db.ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT"),                         # Foreign key constraint for the user_id column
        nullable=False,                                                                             # The user_id column cannot be null
    ) 
    order_date = db.Column(                                                                         # Date and time when the order was placed                
        db.DateTime(timezone=True),                                                                 # Data type for the order_date column
        server_default=db.func.now(),                                                               # Default value for the order_date column is the current time
        nullable=False,                                                                             # The order_date column cannot be null
    ) 
    status = db.Column(db.String(30), nullable=False, server_default="pending")                     # Status of the order (e.g., pending, completed)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)                                     # Total amount for the order

    user = db.relationship("User", back_populates="orders")                                         # Relationship to the User model, back_populates ensures bidirectional relationship
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy=True,
    )
    products = db.relationship(                                                                     # Relationship to the Product model through the order_items association table
        "Product",                                                                                  # Target model for the relationship
        secondary="order_items",                                                                      # Association table for the many-to-many relationship between orders and products
        back_populates="orders",                                                                    # Back-populates the orders attribute on the Product model to maintain bidirectional relationship
        viewonly=True,
        lazy=True,                                                                                   # Load related products lazily
    ) 

    def to_dict(self, include_items=False):                                                         # Convert the order instance to a dictionary, optionally including related order items
        data = {                                                                                    # Dictionary to hold the order data
            "id": self.id,                                                                          # Order ID
            "user_id": self.user_id,                                                                # ID of the user who placed the order
            "order_date": self.order_date.isoformat() if self.order_date else None,                 # Date and time when the order was placed
            "status": self.status,                                                                  # Status of the order (e.g., pending, completed)
            "total_amount": float(self.total_amount) if self.total_amount is not None else None,    # Total amount for the order
        }
        if include_items:                                                                           # Include related order items if requested
            data["order_items"] = [item.to_dict() for item in self.items]                  # List of related order items, converted to dictionaries
        return data                                                                                 # Return the dictionary representation of the order