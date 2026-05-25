"""
context_processors.py
---------------------
Injects Skynet Scanner domain URL into every Mezzanine template context.
Add 'mezzanine_skynetaccessibility_scanner.context_processors.skynet_scanner'
to TEMPLATES[0]['OPTIONS']['context_processors'] in settings.py.
"""


def skynet_scanner(request):
    """
    Injects SKYNET_DOMAIN_URL (the current origin) into template context.
    The browser JS handles all registration and API calls directly.

    FIX: Wrap request.get_host() in a try/except to guard against
    DisallowedHost errors. Django raises DisallowedHost inside get_host()
    when the HTTP_HOST header value (e.g. 'mezzanineskynetscanner.us.com:8000')
    is not present in ALLOWED_HOSTS. A context processor must never let
    that exception bubble up — it would break every page load.

    Instead we fall back to reading HTTP_HOST directly from META, which
    returns the raw header value without Django's host-validation check,
    and strip the port ourselves.
    """
    try:
        raw_host = request.get_host()          # raises DisallowedHost if host not in ALLOWED_HOSTS
    except Exception:
        # Fall back to the raw META header; strip port suffix if present.
        raw_host = request.META.get('HTTP_HOST', 'localhost')

    # Strip port (e.g. 'example.com:8000' -> 'example.com')
    host = raw_host.split(':')[0]

    scheme = 'https' if request.is_secure() else 'http'

    return {
        'SKYNET_DOMAIN_URL': f'{scheme}://{host}',
    }
