import json
import os

def load_locale(language_code="en"):
    """
    Load locale data from JSON file based on language code.
    
    Args:
        language_code (str): The language code (e.g., "en", "es", "fr")
        
    Returns:
        dict: The locale data from the JSON file
        
    Raises:
        FileNotFoundError: If the locale file doesn't exist
        json.JSONDecodeError: If the JSON file is malformed
    """
    path = os.path.join("locales", f"{language_code}.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

