from extensions import db
from models.associations import order_items

class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    order_date = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now(),
        nullable=False,
    )
    status = db.Column(db.String(30), nullable=False, server_default="pending")
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)

    user = db.relationship("User", back_populates="orders")
    products = db.relationship(
        "Product",
        secondary=order_items,
        back_populates="orders",
        lazy=True
    )

    def to_dict(self, include_items=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "order_date": self.order_date.isoformat() if self.order_date else None,
            "status": self.status,
            "total_amount": float(self.total_amount) if self.total_amount is not None else None,
        }
        if include_items:
            data["order_items"] = [product.to_dict() for product in self.products]
        return data