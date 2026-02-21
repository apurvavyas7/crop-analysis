def language_context(request):
    """
    Injects the current language into the template context.
    Default to 'en' if not set in session.
    """
    return {
        'current_lang': request.session.get('lang', 'en')
    }
