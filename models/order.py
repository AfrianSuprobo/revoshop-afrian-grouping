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

    user = db.relationship("User", backref=db.backref("orders", lazy=True))
    products = db.relationship(
        "Product",
        secondary=order_items,
        backref=db.backref("orders", lazy=True),
    )