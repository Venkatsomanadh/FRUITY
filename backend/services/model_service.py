"""
Model service for loading and using ML models for fruit classification and quality assessment.
"""
import logging
import torch
from torchvision import transforms, models
from PIL import Image
import timm
import io
from torch import nn
from typing import Tuple, Optional

from ..config import (
    FRUIT_MODEL_PATH, QUALITY_MODEL_PATH, FRUIT_CLASSES, 
    QUALITY_CLASSES, IMAGE_SIZE, CONFIDENCE_THRESHOLD
)

logger = logging.getLogger(__name__)


class ModelService:
    """Service for managing ML models and predictions."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.fruit_model = None
        self.quality_model = None
        self.fruit_weights = None
        self._load_models()
    
    def _load_models(self):
        """Load both fruit classification and quality models."""
        try:
            logger.info("Loading fruit classification model...")
            self._load_fruit_model()
            logger.info("Loading quality assessment model...")
            self._load_quality_model()
            logger.info("All models loaded successfully")
        except Exception as e:
            logger.error(f"Error loading models: {e}", exc_info=True)
            raise
    
    def _load_fruit_model(self):
        """Load the fruit classification model."""
        try:
            checkpoint = torch.load(FRUIT_MODEL_PATH, map_location="cpu")
            self.fruit_weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
            self.fruit_model = models.efficientnet_b0(weights=self.fruit_weights)
            
            in_features = self.fruit_model.classifier[1].in_features
            self.fruit_model.classifier = nn.Sequential(
                nn.Dropout(0.3), 
                nn.Linear(in_features, len(FRUIT_CLASSES))
            )
            
            self.fruit_model.load_state_dict(checkpoint["model_state_dict"])
            self.fruit_model.eval()
            self.fruit_model.to(self.device)
            logger.info(f"Fruit model loaded from {FRUIT_MODEL_PATH}")
        except FileNotFoundError:
            logger.error(f"Fruit model file not found: {FRUIT_MODEL_PATH}")
            raise
        except Exception as e:
            logger.error(f"Error loading fruit model: {e}", exc_info=True)
            raise
    
    def _load_quality_model(self):
        """Load the quality assessment model."""
        try:
            self.quality_model = timm.create_model('efficientnet_b0', pretrained=False, num_classes=3)
            self.quality_model.load_state_dict(
                torch.load(QUALITY_MODEL_PATH, map_location=self.device)
            )
            self.quality_model.to(self.device)
            self.quality_model.eval()
            logger.info(f"Quality model loaded from {QUALITY_MODEL_PATH}")
        except FileNotFoundError:
            logger.error(f"Quality model file not found: {QUALITY_MODEL_PATH}")
            raise
        except Exception as e:
            logger.error(f"Error loading quality model: {e}", exc_info=True)
            raise
    
    def _preprocess_fruit_image(self, image_bytes: bytes) -> torch.Tensor:
        """Preprocess image for fruit classification."""
        preprocess = transforms.Compose([
            transforms.Resize(IMAGE_SIZE),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=self.fruit_weights.transforms().mean,
                std=self.fruit_weights.transforms().std
            ),
        ])
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return preprocess(img).unsqueeze(0).to(self.device)
    
    def _preprocess_quality_image(self, image_bytes: bytes) -> torch.Tensor:
        """Preprocess image for quality assessment."""
        transform = transforms.Compose([
            transforms.Resize(IMAGE_SIZE),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(10),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        return transform(image).unsqueeze(0).to(self.device)
    
    def predict_fruit(self, image_bytes: bytes) -> Tuple[Optional[str], float]:
        """
        Predict fruit type from image.
        
        Args:
            image_bytes: Image file bytes
            
        Returns:
            Tuple of (fruit_name, confidence_score)
            If confidence is below threshold, returns (None, confidence) to indicate unknown/not a fruit
        """
        try:
            input_tensor = self._preprocess_fruit_image(image_bytes)
            self.fruit_model.to(self.device)
            
            with torch.no_grad():
                outputs = self.fruit_model(input_tensor)
                probs = torch.nn.functional.softmax(outputs, dim=1)
                conf, pred = torch.max(probs, dim=1)
                fruit_name = FRUIT_CLASSES[pred.item()]
                confidence = conf.item()
            
            # Check if confidence is below threshold (likely not a fruit)
            if confidence < CONFIDENCE_THRESHOLD:
                logger.info(f"Low confidence prediction ({confidence:.2f} < {CONFIDENCE_THRESHOLD}): Image may not be a fruit")
                return None, confidence
            
            logger.debug(f"Predicted fruit: {fruit_name} with confidence: {confidence:.2f}")
            return fruit_name, confidence
        except Exception as e:
            logger.error(f"Error predicting fruit: {e}", exc_info=True)
            raise
    
    def predict_quality(self, image_bytes: bytes) -> str:
        """
        Predict fruit quality from image.
        
        Args:
            image_bytes: Image file bytes
            
        Returns:
            Quality label (bad, good, or mixed)
        """
        try:
            input_tensor = self._preprocess_quality_image(image_bytes)
            
            with torch.no_grad():
                outputs = self.quality_model(input_tensor)
                _, preds = torch.max(outputs, 1)
                predicted_label = QUALITY_CLASSES[preds.item()]
            
            logger.debug(f"Predicted quality: {predicted_label}")
            return predicted_label
        except Exception as e:
            logger.error(f"Error predicting quality: {e}", exc_info=True)
            raise


# Global model service instance
model_service = ModelService()

