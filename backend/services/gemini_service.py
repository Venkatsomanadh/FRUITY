"""
Service for interacting with Google Gemini API for recipe suggestions (text-only).
"""
import json
import logging
import os
import random
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import google.generativeai as genai
from time import sleep

# Load environment from .env if present (works across terminals and deployments)
try:
    from dotenv import load_dotenv
    # Load .env from the project root (fruity_frontend directory)
    # This file is in backend/services/, so go up 2 levels to get to fruity_frontend
    env_path = Path(__file__).parent.parent.parent / '.env'
    load_dotenv(env_path)
except Exception:
    pass

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.0-pro")


def _extract_response_text(response: Any) -> Optional[str]:
    """
    Safely extract text from a Gemini SDK response.
    Handles cases where response.text is unavailable due to empty Parts.
    """
    # Fast path
    if hasattr(response, "text"):
        try:
            txt = response.text
            if isinstance(txt, str) and txt.strip():
                return txt
        except Exception:
            pass

    # Try candidates -> content -> parts
    try:
        candidates = getattr(response, "candidates", None) or []
        for cand in candidates:
            # finish_reason could be useful for diagnostics
            content = getattr(cand, "content", None)
            if not content:
                continue
            parts = getattr(content, "parts", None) or []
            collected: list[str] = []
            for part in parts:
                # Newer SDKs may expose text as .text or dict-like
                txt = getattr(part, "text", None)
                if not txt and isinstance(part, dict):
                    txt = part.get("text")
                if isinstance(txt, str) and txt.strip():
                    collected.append(txt)
            if collected:
                return "\n".join(collected).strip()
    except Exception:
        pass

    # Fallback to str()
    try:
        fallback = str(response)
        return fallback if fallback and fallback != "None" else None
    except Exception:
        return None


def _build_prompt(fruit_name: str, freshness: str, confidence_pct: float) -> str:
    freshness_lower = freshness.lower()
    safety_focus = (
        "Prioritise food safety. Assume the fruit needs cooking, baking, or blending to make it safe and appetising. "
        "Explicitly warn if the fruit should be discarded. "
        "Offer three restorative recipe ideas that minimise health risk."
        if freshness_lower != "fresh"
        else "Assume the fruit is ready to eat. Focus on nutritious, flavourful ideas."
    )

    prompt = f"""
You are a culinary expert and food-safety coach. A model detected the following details:
- Fruit: {fruit_name}
- Freshness: {freshness}
- Detection Confidence: {confidence_pct:.1f}%

{safety_focus}

Please respond in strict JSON (no markdown, no commentary) with the following shape:
{{
  "safety_advice": "one concise paragraph about handling or consuming the fruit safely",
  "confidence_note": "note reflecting the detection confidence and any caveats",
  "recipes": [
    {{
      "title": "catchy recipe name",
      "suitability": "why this recipe matches the freshness condition",
      "description": "brief overview of taste/texture",
      "ingredients": ["list", "of", "household", "ingredients"],
      "steps": ["short imperative step 1", "step 2", "step 3"]
    }},
    {{"title": "... second recipe ..."}},
    {{"title": "... third recipe ..."}}
  ]
}}

Rules:
- Provide exactly three recipes.
- Keep ingredient lists between 4 and 8 items.
- Keep steps between 3 and 5 concise instructions.
- For not-fresh or mixed fruit, explain how the recipe mitigates spoilage risk.
- Use everyday pantry ingredients when possible.
- Respond ONLY with valid JSON, no markdown code blocks, no explanatory text.
"""
    return prompt.strip()


def _extract_json_payload(raw: str) -> Optional[Dict[str, Any]]:
    if not raw:
        return None
    raw = raw.strip()
    # Remove markdown code blocks if present
    if raw.startswith("```json"):
        raw = raw[7:]
    elif raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()
    
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    # Try to find JSON object in the response
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(raw[start : end + 1])
        except json.JSONDecodeError:
            return None
    return None


def _select_fallback_model(preferred: Optional[str] = None) -> Optional[str]:
    """
    Return a supported model name for text generation as a fallback.
    Preference order:
      1) preferred if available
      2) gemini-1.5-flash (or variants) if available
      3) gemini-1.0-pro (or gemini-pro) if available
      4) any model that supports generateContent
    """
    try:
        models = list(genai.list_models())
    except Exception as exc:
        logging.getLogger(__name__).warning(f"Failed to list Gemini models: {exc}")
        return None

    def supports_generate_content(m) -> bool:
        try:
            methods = getattr(m, "supported_generation_methods", None)
            return methods and ("generateContent" in methods or "generate_content" in methods)
        except Exception:
            return False

    # Normalize names to simple strings
    def model_name(m):
        try:
            # Some SDKs expose name as 'models/xxx'
            name = getattr(m, "name", "")
            return name.split("/")[-1] if name else ""
        except Exception:
            return ""

    # Exclude preview/unstable models to reduce quota/rate-limit surprises
    def is_stable(name: str) -> bool:
        lname = name.lower()
        return ("preview" not in lname) and ("exp" not in lname) and ("vision" not in lname)

    name_to_model = {
        model_name(m): m
        for m in models
        if supports_generate_content(m) and is_stable(model_name(m))
    }
    available_names = list(name_to_model.keys())

    # If preferred exists, use it
    if preferred and preferred in available_names:
        return preferred

    # Try common text-capable models in order
    # Prefer cheaper/stable and commonly available models
    common_candidates = [
        "gemini-1.5-flash-8b",
        "gemini-1.5-flash",
        "gemini-1.5-flash-001",
        "gemini-1.0-pro",
        "gemini-pro",
    ]
    for candidate in common_candidates:
        if candidate in available_names:
            return candidate

    # Fallback to any available model
    return available_names[0] if available_names else None


def generate_recipe_suggestion(
    fruit_name: str,
    freshness: str,
    confidence_pct: float,
    image_data_url: Optional[str] = None,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Text-only recipe generation via Google Gemini API.

    Returns (parsed_json, error_message).
    """
    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY not set."

    # Configure Gemini API
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as exc:
        logger.error(f"Failed to configure Gemini API: {exc}")
        return None, f"Failed to configure Gemini API: {str(exc)}"

    base_prompt = _build_prompt(fruit_name, freshness, confidence_pct)

    # Enhanced retry with backoff for rate limiting and transient errors
    max_retries = 5
    last_error: Optional[str] = None
    model_name_in_use = GEMINI_MODEL
    attempted_fallback = False
    switched_to_low_cost_on_429 = False
    last_raw_content: Optional[str] = None
    concise_hint_used = False
    
    for attempt in range(max_retries):
        try:
            # Use enhanced prompt on retry attempts
            current_prompt = base_prompt
            if attempt > 0:
                current_prompt = base_prompt + "\n\nIMPORTANT: Respond with ONLY valid JSON, no other text."
            
            # Initialize the model
            model = genai.GenerativeModel(model_name_in_use)
            
            # Generate content with JSON response format
            generation_config = {
                "temperature": 0.6,
                "top_p": 0.9,
                "top_k": 40,
                "max_output_tokens": 2048,
                "response_mime_type": "application/json",
            }
            
            response = model.generate_content(
                current_prompt,
                generation_config=generation_config,
            )
            
            # Extract text from response
            content = _extract_response_text(response)
            
            if not content:
                # Attempt a concise retry on empty content
                if not concise_hint_used and attempt < max_retries - 1:
                    concise_hint_used = True
                    base_prompt = base_prompt + "\n\nIMPORTANT: Respond with ONLY valid JSON. Keep output concise."
                    continue
                raise ValueError("Empty response from Gemini API (no text parts)")
            
            # Parse JSON response
            parsed = _extract_json_payload(content)
            if not parsed:
                last_raw_content = content
                logger.warning(f"Gemini response could not be parsed as JSON. Raw response: {content[:200]}")
                # Retry with enhanced prompt if not on last attempt
                if attempt < max_retries - 1:
                    continue
                # On final attempt, return a raw-text fallback so the UI can still show ideas
                return {"raw_text": content}, None
            
            if "recipes" not in parsed or not isinstance(parsed["recipes"], list):
                return None, "AI response missing recipe data."
            
            parsed.setdefault("safety_advice", "")
            parsed.setdefault("confidence_note", "")
            parsed["recipes"] = parsed["recipes"][:3]
            return parsed, None
            
        except Exception as exc:
            last_error = str(exc)
            error_msg_lower = last_error.lower()
            
            # Handle SDK quick accessor error: retry with concise JSON hint
            if "quick accessor requires the response to contain a valid `part`" in error_msg_lower or "quick accessor requires the response to contain a valid" in error_msg_lower:
                if not concise_hint_used and attempt < max_retries - 1:
                    concise_hint_used = True
                    base_prompt = base_prompt + "\n\nIMPORTANT: Respond with ONLY valid JSON. Keep output concise."
                    continue

            # If model not found/unsupported, try selecting a fallback once
            if ("not found" in error_msg_lower or "is not supported for generatecontent" in error_msg_lower) and not attempted_fallback:
                fallback = _select_fallback_model(preferred=GEMINI_MODEL)
                if fallback and fallback != model_name_in_use:
                    logger.warning(f"Model '{model_name_in_use}' unavailable. Falling back to '{fallback}'.")
                    model_name_in_use = fallback
                    attempted_fallback = True
                    # Immediate retry with fallback without counting against backoff attempts
                    continue

            # Handle rate limiting (429) or quota errors
            if "429" in last_error or "quota" in error_msg_lower or "rate limit" in error_msg_lower:
                # On first rate-limit, attempt switching to a more available/cheaper model before backoff
                if not switched_to_low_cost_on_429:
                    low_cost_candidates = ["gemini-1.5-flash-8b", "gemini-1.5-flash", "gemini-1.0-pro", "gemini-pro"]
                    fallback = next((m for m in low_cost_candidates if m != model_name_in_use), None)
                    # If the simple pick isn't available, ask the API for a stable fallback
                    stable_fallback = _select_fallback_model(preferred=fallback)
                    if stable_fallback and stable_fallback != model_name_in_use:
                        logger.warning(f"Rate limit encountered. Switching model to '{stable_fallback}' to reduce usage.")
                        model_name_in_use = stable_fallback
                        switched_to_low_cost_on_429 = True
                        continue

                wait_time = min(2 ** attempt + random.uniform(0, 1), 60)  # Cap at 60 seconds
                logger.warning(
                    "Gemini rate limit/quota error. Waiting %.2f seconds. Attempt %s/%s",
                    wait_time, attempt + 1, max_retries
                )
                if attempt < max_retries - 1:
                    sleep(wait_time)
                    continue
                else:
                    logger.error("Gemini rate limit exceeded after %s attempts", max_retries)
                    return None, "Gemini API rate limit exceeded. Please try again in a few moments."
            
            # Handle server errors (5xx equivalent)
            elif "500" in last_error or "503" in last_error or "server" in error_msg_lower:
                wait_time = min(2 ** attempt + random.uniform(0, 0.5), 10)
                logger.warning(
                    "Gemini server error. Waiting %.2f seconds. Attempt %s/%s",
                    wait_time, attempt + 1, max_retries
                )
                if attempt < max_retries - 1:
                    sleep(wait_time)
                    continue
                else:
                    return None, f"Gemini API server error: {last_error}"
            
            # Handle authentication errors (don't retry)
            elif "401" in last_error or "403" in last_error or "api key" in error_msg_lower or "authentication" in error_msg_lower:
                logger.error("Gemini API authentication error: %s", last_error)
                return None, f"Gemini API authentication error: {last_error}"
            
            # For other errors, retry with exponential backoff
            else:
                wait_time = min(2 ** attempt + random.uniform(0, 0.5), 5)
                logger.warning(
                    "Gemini API error. Waiting %.2f seconds. Attempt %s/%s: %s",
                    wait_time, attempt + 1, max_retries, last_error
                )
                if attempt < max_retries - 1:
                    sleep(wait_time)
                    continue
                else:
                    logger.error("Gemini API request failed after %s attempts: %s", max_retries, last_error)
                    return None, f"Failed to generate recipe suggestions: {last_error}"

    # If we exhausted all retries without success
    return None, f"Gemini API request failed after {max_retries} attempts: {last_error}"

