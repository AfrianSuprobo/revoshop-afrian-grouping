import os                                                                       # Import the os module for accessing environment variables
from dotenv import load_dotenv                                                  # Import for loading environment variables from a .env file

load_dotenv()                                                                   # Load environment variables from a .env file into the environment

database_url = os.getenv("DATABASE_URL")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
class Config:                                                                   # Configuration class for Flask application
    SQLALCHEMY_DATABASE_URI = database_url                                     # Database connection URI
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-fallback-secret-key-minimum-32-bytes")                    # Secret key for session management and security
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")   # Enable or disable debug mode based on environment variable
    SQLALCHEMY_TRACK_MODIFICATIONS = False                                      # Disable SQLAlchemy event system to save resources