"""
Configuration settings for the Fruity API backend.
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent.parent

# Model paths
MODELS_DIR = BASE_DIR / "trained_models"
FRUIT_MODEL_PATH = MODELS_DIR / "best_fruit_model.pth"
QUALITY_MODEL_PATH = MODELS_DIR / "fruit_quality_model_torch.pth"

# Server configuration
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "5000"))
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# CORS configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

# Model configuration
FRUIT_CLASSES = [
    'apple', 'banana', 'cherry', 'chickoo', 'grapes', 
    'guava', 'kiwi', 'mango', 'orange', 'pomegranate', 'strawberry'
]

QUALITY_CLASSES = ["bad", "good", "mixed"]

FRESHNESS_MAP = {
    'good': 'Fresh',
    'bad': 'Not Fresh',
    'mixed': 'Mixed'
}

# Image processing
IMAGE_SIZE = (224, 224)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Model prediction thresholds
CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence (0.0-1.0) to accept a prediction as valid
# If confidence is below this, the image is likely not a fruit

# Device configuration
device = None  # Will be set in model_service
