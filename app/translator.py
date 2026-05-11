from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory

# Ensure consistent results from langdetect
DetectorFactory.seed = 0

def detect_language(text: str) -> str:
    """
    Detects the language of the input text.
    Returns 'en', 'fr', or 'unknown'.
    """
    if not text.strip():
        return "unknown"
    try:
        lang = detect(text)
        if lang in ['en', 'fr']:
            return lang
        return "en" # Default to English if not sure but not explicitly French
    except Exception:
        return "en"

def translate_text(text: str, source: str = 'auto', target: str = 'en') -> str:
    """
    Translates text from source to target language.
    """
    if source == target:
        return text
    try:
        translated = GoogleTranslator(source=source, target=target).translate(text)
        return translated
    except Exception as e:
        print(f"Translation error: {e}")
        return text
