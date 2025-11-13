"""
Fruity Backend API
"""
import logging
import os
from pathlib import Path
from flask import Flask
from flask_cors import CORS

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env from the project root (fruity_frontend directory)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(env_path)
except Exception:
    pass

from .config import SERVER_HOST, SERVER_PORT, DEBUG, CORS_ORIGINS
from .routes.api import api_bp
from .routes.auth import auth_bp


def setup_logging():
    """Configure logging for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def create_app() -> Flask:
    """
    Create and configure the Flask application.
    
    Returns:
        Configured Flask application instance
    """
    setup_logging()
    logger = logging.getLogger(__name__)
    
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, origins=CORS_ORIGINS, supports_credentials=True)
    
    # Register blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    
    logger.info("Fruity API application created successfully")
    return app


def run_app():
    """Run the Flask application."""
    app = create_app()
    logger = logging.getLogger(__name__)
    
    logger.info(f"Starting Fruity API server on {SERVER_HOST}:{SERVER_PORT}")
    logger.info(f"Debug mode: {DEBUG}")
    
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=DEBUG)



