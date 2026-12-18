from itertools import product                                                       # Import product for iterating over products in the category
from extensions import db                                                           # Import the SQLAlchemy instance from extensions.py

class Category(db.Model):                                                           # Category model representing product categories in the database
    __tablename__ = "categories"                                                    # Name of the table in the database for the Category model

    id = db.Column(db.Integer, primary_key=True)                                    # Primary key for the category
    category_name = db.Column(db.String(100), unique=True, nullable=False)          # Name of the category, must be unique and not null
    created_at = db.Column(                                                         # Creation timestamp for the category
        db.DateTime(timezone=True),                                                 # Data type for the creation timestamp
        server_default=db.func.now(),                                               # Default value for the creation timestamp is the current time
        nullable=False,                                                             # The creation timestamp cannot be null
    )

    # One-to-many: a category has many products
    products = db.relationship("Product", back_populates="category", lazy=True)     # Relationship to the Product model, back_populates ensures bidirectional relationship

    def to_dict(self, include_products=False):                                      # Convert the category instance to a dictionary, optionally including related products
        data = {                                                                    # Dictionary to hold the category data
            "id": self.id,                                                          # ID of the category
            "category_name": self.category_name,                                    # Name of the category
            "created_at": self.created_at.isoformat() if self.created_at else None, # Creation timestamp of the category
        }
        if include_products:                                                        # Include related products if requested
            data["products"] = [product.to_dict() for product in self.products]     # Convert each related product to a dictionary
        return data                                                                 # Return the dictionary representation of the category