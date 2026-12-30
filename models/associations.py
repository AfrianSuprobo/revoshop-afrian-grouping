from extensions import db                                                       # Import the SQLAlchemy instance from extensions.py  

class OrderItem(db.Model):
    __tablename__ = "order_items"

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id", onupdate="CASCADE", ondelete="CASCADE"),
        primary_key=True
    )
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT"),
        primary_key=True
    )
    quantity = db.Column(db.Integer, nullable=False, server_default="1", default=1)
    unit_price = db.Column(
        db.Numeric(10, 2), nullable=False, server_default="0.00", default=0.00
    )

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product", back_populates="order_items_assoc")

    def to_dict(self):
        unit_price = float(self.unit_price) if self.unit_price is not None else 0.0
        return {
            "product_id": self.product_id,
            "product_name": self.product.product_name if self.product else None,
            "quantity": self.quantity,
            "unit_price": unit_price,
            "subtotal": round(unit_price * self.quantity, 2),
        }