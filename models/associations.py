from extensions import db                                                       # Import the SQLAlchemy instance from extensions.py  

order_items = db.Table(                                                         # Association table for orders and products
    "order_items", 
    db.Column(                                                                  # Column for the order ID
        "order_id",                                                             # Name of the column in the association table
        db.Integer,                                                             # Data type of the column
        db.ForeignKey("orders.id", onupdate="CASCADE", ondelete="CASCADE"),     # Foreign key constraint referencing the orders table
        primary_key=True,                                                       # Set as primary key for the association table
    ),
    db.Column(                                                                  # Column for the product ID
        "product_id",                                                           # Name of the column in the association table
        db.Integer,                                                             # Data type of the column
        db.ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT"),  # Foreign key constraint referencing the products table
        primary_key=True,                                                       # Set as primary key for the association table
    ),
)