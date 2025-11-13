"""
Service for managing nutrition data using Fruityvice API.
"""
import logging
import requests
from typing import Dict, Optional
from functools import lru_cache

logger = logging.getLogger(__name__)

# Fruityvice API base URL
FRUITYVICE_API_BASE = "https://www.fruityvice.com/api/fruit"

# Fruit name mapping (our model names to Fruityvice API names)
FRUIT_NAME_MAPPING = {
    'apple': 'apple',
    'banana': 'banana',
    'cherry': 'cherry',
    'chickoo': 'sapodilla',  # Chickoo is also known as sapodilla
    'grapes': 'grape',
    'guava': 'guava',
    'kiwi': 'kiwi',
    'mango': 'mango',
    'orange': 'orange',
    'pomegranate': 'pomegranate',
    'strawberry': 'strawberry'
}


def _format_nutrition_data(api_data: Dict) -> Dict[str, str]:
    """
    Format Fruityvice API response to match our frontend format.
    
    Args:
        api_data: Raw API response from Fruityvice
        
    Returns:
        Formatted nutrition data dictionary
    """
    if not api_data or 'nutritions' not in api_data:
        return {}
    
    nutritions = api_data['nutritions']
    
    formatted = {}
    
    # Map common nutrition fields
    if 'calories' in nutritions:
        formatted['Calories'] = f"{nutritions['calories']} kcal"
    
    if 'carbohydrates' in nutritions:
        formatted['Carbs'] = f"{nutritions['carbohydrates']} g"
    
    if 'fiber' in nutritions:
        formatted['Fiber'] = f"{nutritions['fiber']} g"
    
    if 'protein' in nutritions:
        formatted['Protein'] = f"{nutritions['protein']} g"
    
    if 'fat' in nutritions:
        formatted['Fat'] = f"{nutritions['fat']} g"
    
    if 'sugar' in nutritions:
        formatted['Sugar'] = f"{nutritions['sugar']} g"
    
    # Vitamins and minerals
    if 'vitaminC' in nutritions:
        formatted['Vitamin C'] = f"{nutritions['vitaminC']} mg"
    
    if 'vitaminA' in nutritions:
        formatted['Vitamin A'] = f"{nutritions['vitaminA']} IU"
    
    if 'calcium' in nutritions:
        formatted['Calcium'] = f"{nutritions['calcium']} mg"
    
    if 'iron' in nutritions:
        formatted['Iron'] = f"{nutritions['iron']} mg"
    
    if 'potassium' in nutritions:
        formatted['Potassium'] = f"{nutritions['potassium']} mg"
    
    return formatted


@lru_cache(maxsize=128)
def get_nutrition_data(fruit_name: Optional[str] = None) -> Dict:
    """
    Get nutrition data for a specific fruit from Fruityvice API.
    
    Args:
        fruit_name: Fruit name (lowercase). If None, returns empty dict.
        
    Returns:
        Dictionary with formatted nutrition data
    """
    if not fruit_name:
        return {}
    
    fruit_lower = fruit_name.lower()
    
    # Map our fruit name to Fruityvice API name
    api_fruit_name = FRUIT_NAME_MAPPING.get(fruit_lower)
    
    if not api_fruit_name:
        logger.warning(f"No API mapping found for fruit: {fruit_name}")
        return {}
    
    try:
        # Make API request
        url = f"{FRUITYVICE_API_BASE}/{api_fruit_name}"
        logger.info(f"Fetching nutrition data from Fruityvice API for: {api_fruit_name}")
        
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        api_data = response.json()
        formatted_data = _format_nutrition_data(api_data)
        
        logger.info(f"Successfully fetched nutrition data for {fruit_name}")
        return formatted_data
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching nutrition data from Fruityvice API for {fruit_name}: {e}")
        return {}
    except Exception as e:
        logger.error(f"Unexpected error processing nutrition data for {fruit_name}: {e}", exc_info=True)
        return {}


def get_all_nutrition() -> Dict:
    """
    Get nutrition data for all supported fruits from Fruityvice API.
    Fetches nutrition data for each fruit we support individually.
    
    Returns:
        Dictionary with all supported fruits and their nutrition data
    """
    result = {}
    
    # Fetch nutrition data for each supported fruit
    for our_fruit_name, api_fruit_name in FRUIT_NAME_MAPPING.items():
        try:
            nutrition = get_nutrition_data(our_fruit_name)
            if nutrition:
                result[our_fruit_name] = nutrition
        except Exception as e:
            logger.warning(f"Failed to fetch nutrition for {our_fruit_name}: {e}")
            continue
    
    logger.info(f"Successfully fetched nutrition data for {len(result)} fruits")
    return result

