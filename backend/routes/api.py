"""
API routes for the Fruity application.
"""
import logging
import os
from flask import Blueprint, request, jsonify
from werkzeug.exceptions import BadRequest

from ..services.model_service import model_service
from ..services.nutrition_service import get_nutrition_data, get_all_nutrition
from ..services import gemini_service
from ..utils.validators import validate_image_file
from ..config import FRESHNESS_MAP

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'message': 'Fruity API is running'
    }), 200


@api_bp.route('/analyze', methods=['POST'])
def analyze_image():
    """
    Analyze uploaded fruit image.
    
    Expected request:
        - Content-Type: multipart/form-data
        - Field name: 'image'
        - File: Image file (jpg, png, jpeg, etc.)
    
    Returns:
        JSON response with fruit name, freshness, confidence, and nutrition data
    """
    try:
        # Validate file
        file = request.files.get('image')
        is_valid, error_msg = validate_image_file(file)
        
        if not is_valid:
            logger.warning(f"Invalid file upload: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Read image bytes
        image_bytes = file.read()
        
        if not image_bytes:
            return jsonify({'error': 'File is empty'}), 400
        
        logger.info(f"Processing image: {file.filename} ({len(image_bytes)} bytes)")
        
        # Predict fruit type
        fruit_name, confidence = model_service.predict_fruit(image_bytes)
        
        # Check if prediction confidence is too low (likely not a fruit)
        if fruit_name is None:
            confidence_pct = round(confidence * 100, 2)
            logger.warning(f"Low confidence prediction ({confidence_pct}%): Image may not be a fruit")
            return jsonify({
                'error': 'Not a fruit',
                'message': f'This image does not appear to be a fruit. Confidence: {confidence_pct}%',
                'confidence': confidence_pct,
                'is_unknown': True
            }), 400
        
        # Reset file pointer for quality prediction
        file.seek(0)
        image_bytes = file.read()
        
        # Predict quality
        quality = model_service.predict_quality(image_bytes)
        
        # Map quality to freshness
        freshness = FRESHNESS_MAP.get(quality, 'Unknown')
        
        # Get nutrition data from Fruityvice API
        nutrition = get_nutrition_data(fruit_name)
        
        # Log if nutrition data is empty
        if not nutrition:
            logger.warning(f"No nutrition data available for {fruit_name} from API")
        
        # Format response
        confidence_pct = round(confidence * 100, 2)

        result = {
            'fruit': fruit_name.capitalize(),
            'freshness': freshness,
            'confidence': confidence_pct,
            'nutrition': nutrition
        }

        # Record AI availability for the frontend (Gemini only)
        result['ai_available'] = bool(os.getenv('GEMINI_API_KEY'))
        
        logger.info(f"Analysis complete: {fruit_name} ({freshness}) - {confidence*100:.1f}% confidence")
        return jsonify(result), 200
        
    except BadRequest as e:
        logger.error(f"Bad request: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error analyzing image: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': 'An error occurred while processing the image'
        }), 500


@api_bp.route('/nutrition', methods=['GET'])
def get_all_nutrition_endpoint():
    """Get nutrition data for all fruits from Fruityvice API."""
    try:
        nutrition_data = get_all_nutrition()
        
        if not nutrition_data:
            return jsonify({
                'error': 'No nutrition data available',
                'message': 'Failed to fetch nutrition data from external API'
            }), 503
        
        return jsonify(nutrition_data), 200
    except Exception as e:
        logger.error(f"Error fetching nutrition data: {e}", exc_info=True)
        return jsonify({'error': 'Failed to fetch nutrition data'}), 500


@api_bp.route('/nutrition/<fruit>', methods=['GET'])
def get_fruit_nutrition(fruit: str):
    """Get nutrition data for a specific fruit."""
    try:
        nutrition = get_nutrition_data(fruit)
        
        if not nutrition:
            return jsonify({
                'error': 'Fruit not found',
                'message': f'No nutrition data available for {fruit}'
            }), 404
        
        return jsonify({fruit.lower(): nutrition}), 200
    except Exception as e:
        logger.error(f"Error fetching nutrition for {fruit}: {e}", exc_info=True)
        return jsonify({'error': 'Failed to fetch nutrition data'}), 500


@api_bp.route('/recipe/<fruit>/<freshness>', methods=['GET', 'POST'])
def get_recipe_suggestion(fruit: str, freshness: str):
    """Get recipe suggestions for a fruit based on its freshness."""
    try:
        # URL decode the parameters (Flask should do this automatically, but ensure it)
        from urllib.parse import unquote
        fruit = unquote(fruit)
        freshness = unquote(freshness)
        
        # Validate freshness parameter
        valid_freshness = ['Fresh', 'Not Fresh', 'Mixed']
        if freshness not in valid_freshness:
            logger.warning(f"Invalid freshness value received: '{freshness}' (expected one of: {valid_freshness})")
            return jsonify({
                'error': 'Invalid freshness value',
                'message': f'Freshness must be one of: {", ".join(valid_freshness)}',
                'received': freshness
            }), 400

        # Confidence can come from query (GET) or form (POST)
        try:
            confidence_pct = float(request.args.get('confidence', request.form.get('confidence', 100)))
        except (ValueError, TypeError):
            confidence_pct = 100.0
            logger.warning(f"Invalid confidence value, using default: 100")

        logger.info(f"Generating recipe for fruit: {fruit}, freshness: {freshness}, confidence: {confidence_pct}%")

        # Text-only mode: ignore images
        image_data_url = None

        suggestion, recipe_error = gemini_service.generate_recipe_suggestion(
            fruit, freshness, confidence_pct, image_data_url=image_data_url
        )

        if recipe_error:
            logger.error(f"Recipe generation error: {recipe_error}")

        response_payload = {
            'fruit': fruit,
            'freshness': freshness,
            'ai_recipes': suggestion,
        }

        if recipe_error:
            response_payload['ai_recipes_error'] = recipe_error

        return jsonify(response_payload), 200

    except Exception as e:
        logger.error(f"Error generating recipe for {fruit} ({freshness}): {e}", exc_info=True)
        return jsonify({'error': 'Failed to generate recipe suggestion', 'message': str(e)}), 500

