
from django import template
from analytics.translations import TRANSLATIONS

register = template.Library()

@register.filter
def translate(value, lang_code='en'):
    """
    Translates a value based on the language code using the custom dictionary.
    Usage: {{ some_value|translate:request.session.lang }}
    """
    if not value or not lang_code or lang_code == 'en':
        return value
    
    lang_dict = TRANSLATIONS.get(lang_code, {})
    return lang_dict.get(value, value)
