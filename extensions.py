from flask_sqlalchemy import SQLAlchemy         # Import SQLAlchemy for database interactions
from flask_migrate import Migrate               # Import Migrate for handling database migrations

db = SQLAlchemy()                               # Initialize SQLAlchemy for database interactions
migrate = Migrate()                             # Initialize Migrate for handling database migrations