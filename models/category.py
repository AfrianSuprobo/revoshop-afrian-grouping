from itertools import product

from extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False,
    )

    # One-to-many: a category has many products
    products = db.relationship("Product", back_populates="category", lazy=True)

    def to_dict(self, include_products=False):
        data = {
            "id": self.id,
            "category_name": self.category_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_products:
            data["products"] = [product.to_dict() for product in self.products]
        return data