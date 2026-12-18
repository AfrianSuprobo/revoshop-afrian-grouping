from extensions import db                                                                           # Import the SQLAlchemy instance from extensions.py

class User(db.Model):                                                                               # Define the User model representing users in the database
    __tablename__ = "users"                                                                         # Specify the name of the table in the database for this model

    id = db.Column(db.Integer, primary_key=True)                                                    # Primary key for the user
    username = db.Column(db.String(100), nullable=False)                                            # Username of the user
    email = db.Column(db.String(100), unique=True, nullable=False)                                  # Email of the user, must be unique
    password_hash = db.Column(db.String(255), nullable=False)                                       # Hashed password for secure storage
    created_at = db.Column(                                                                         # Date and time when the user was created
        db.DateTime(timezone=True),                                                                 # Data type for the created_at column
        server_default=db.func.now(),                                                               # Default value for the created_at column is the current time
        nullable=False,                                                                             # The created_at column cannot be null
    ) 
    role = db.Column(db.String(20), nullable=False, server_default="customer", default="customer")  # Role of the user, default is "customer"
    
    # One-to-many: a user can have many orders
    orders = db.relationship("Order", back_populates="user", lazy=True)                             # Relationship to the Order model, a user can have many orders

    def to_dict(self):                                                                              # Convert the User object to a dictionary representation
        return {                                                                                    # Dictionary representation of the User instance
            "id": self.id,                                                                          # ID of the user
            "username": self.username,                                                              # Username of the user
            "email": self.email,                                                                    # Email of the user
            "role": self.role,                                                                      # Role of the user
            "created_at": self.created_at.isoformat() if self.created_at else None,                 # Date and time when the user was created
            "orders": [order.to_dict() for order in self.orders] if self.orders else [],            # List of orders associated with the user
        }